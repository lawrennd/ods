"""Download timeout and mirror fallback (CIP-000A). No test touches the network."""
from __future__ import absolute_import

import json
import os
import socket
from urllib.error import HTTPError, URLError

import pytest
import yaml

import pods
from pods import access

PRIMARY = "http://primary.example/data"
MIRROR = "https://mirror.example/raw/data"


class FakeResponse(object):
    """Just enough of an HTTP response for download_url."""

    def __init__(self, payload, fail_after=None):
        self._chunks = [payload[i:i + 4] for i in range(0, len(payload), 4)]
        self._fail_after = fail_after

    def info(self):
        return {}

    def read(self, size):
        if self._fail_after is not None and self._fail_after <= 0:
            raise socket.timeout("read timed out")
        if self._fail_after is not None:
            self._fail_after -= 1
        return self._chunks.pop(0) if self._chunks else b""


class FakeNetwork(object):
    """Stands in for urlopen: serves payloads by url, raises for the rest."""

    def __init__(self, served=None, failures=None):
        self.served = served or {}
        self.failures = failures or {}
        self.requested = []
        self.timeouts = []

    def __call__(self, url, timeout=None):
        self.requested.append(url)
        self.timeouts.append(timeout)
        if url in self.failures:
            raise self.failures[url]
        if url in self.served:
            return self.served[url]
        raise URLError("unreachable: " + url)


@pytest.fixture
def network(monkeypatch, tmp_path):
    """Isolate DATAPATH and replace urlopen with a FakeNetwork."""
    monkeypatch.setattr(access, "DATAPATH", str(tmp_path))
    monkeypatch.setattr(access, "_demoted_prefixes", set())
    fake = FakeNetwork()
    monkeypatch.setattr("urllib.request.urlopen", fake)
    return fake


@pytest.fixture
def resource(monkeypatch):
    """A one-file dataset whose primary has a single mirror."""
    entry = {
        "citation": "",
        "details": "test",
        "license": None,
        "size": None,
        "urls": [PRIMARY],
        "files": [["a.txt"]],
        "mirrors": {PRIMARY: [MIRROR]},
    }
    monkeypatch.setitem(access.data_resources, "fake_set", entry)
    return entry


def _download():
    return access.download_data("fake_set", prompt=lambda message: True)


def _saved(tmp_path, name="a.txt"):
    return tmp_path / "fake_set" / name


def test_mirror_urls_replace_the_matching_prefix():
    mirrors = {PRIMARY: [MIRROR, "https://other.example"]}
    assert access.mirror_urls(PRIMARY + "/x/y.txt", mirrors) == [
        MIRROR + "/x/y.txt",
        "https://other.example/x/y.txt",
    ]
    assert access.mirror_urls("http://elsewhere.example/y.txt", mirrors) == []
    assert access.mirror_urls(PRIMARY + "/y.txt", None) == []


def test_primary_success_never_tries_the_mirror(network, resource, tmp_path):
    network.served[PRIMARY + "/a.txt"] = FakeResponse(b"primary bytes")
    _download()
    assert network.requested == [PRIMARY + "/a.txt"]
    assert _saved(tmp_path).read_bytes() == b"primary bytes"


def test_url_error_falls_back_to_the_mirror(network, resource, tmp_path):
    network.served[MIRROR + "/a.txt"] = FakeResponse(b"mirror bytes")
    _download()
    assert network.requested == [PRIMARY + "/a.txt", MIRROR + "/a.txt"]
    assert _saved(tmp_path).read_bytes() == b"mirror bytes"


def test_http_error_falls_back_to_the_mirror(network, resource, tmp_path):
    network.failures[PRIMARY + "/a.txt"] = HTTPError(
        PRIMARY + "/a.txt", 503, "unavailable", {}, None
    )
    network.served[MIRROR + "/a.txt"] = FakeResponse(b"mirror bytes")
    _download()
    assert _saved(tmp_path).read_bytes() == b"mirror bytes"


def test_timeout_falls_back_to_the_mirror(network, resource, tmp_path):
    network.failures[PRIMARY + "/a.txt"] = socket.timeout("timed out")
    network.served[MIRROR + "/a.txt"] = FakeResponse(b"mirror bytes")
    _download()
    assert network.requested == [PRIMARY + "/a.txt", MIRROR + "/a.txt"]
    assert _saved(tmp_path).read_bytes() == b"mirror bytes"


def test_a_failed_primary_is_not_retried_for_every_file(network, resource, tmp_path):
    """A dead host costs one timeout, not one per file."""
    resource["files"] = [["a.txt", "b.txt", "c.txt"]]
    for name in ("a.txt", "b.txt", "c.txt"):
        network.served[MIRROR + "/" + name] = FakeResponse(name.encode())
    _download()
    assert network.requested == [
        PRIMARY + "/a.txt",  # the only attempt on the dead primary
        MIRROR + "/a.txt",
        MIRROR + "/b.txt",
        MIRROR + "/c.txt",
    ]
    assert _saved(tmp_path, "c.txt").read_bytes() == b"c.txt"


def test_a_demoted_primary_is_still_the_last_resort(network, resource, tmp_path):
    """If the mirror lacks a file the primary can still supply it."""
    resource["files"] = [["a.txt", "b.txt"]]
    network.served[MIRROR + "/a.txt"] = FakeResponse(b"mirror a")
    network.served[PRIMARY + "/b.txt"] = FakeResponse(b"primary b")
    _download()
    assert network.requested == [
        PRIMARY + "/a.txt",
        MIRROR + "/a.txt",
        MIRROR + "/b.txt",
        PRIMARY + "/b.txt",
    ]
    assert _saved(tmp_path, "b.txt").read_bytes() == b"primary b"


def test_stalled_read_removes_the_partial_file_before_the_mirror(
    network, resource, tmp_path
):
    network.served[PRIMARY + "/a.txt"] = FakeResponse(
        b"0123456789abcdef", fail_after=2
    )
    network.served[MIRROR + "/a.txt"] = FakeResponse(b"mirror")
    _download()
    assert _saved(tmp_path).read_bytes() == b"mirror"


def test_every_source_failing_raises_the_primary_error(network, resource, tmp_path):
    network.served[PRIMARY + "/a.txt"] = FakeResponse(
        b"0123456789abcdef", fail_after=1
    )
    network.failures[MIRROR + "/a.txt"] = URLError("mirror down")
    # The primary dies mid-read, leaving a partial file; neither source works.
    with pytest.raises(OSError, match="read timed out"):
        _download()
    assert not _saved(tmp_path).exists()


def test_every_source_failing_on_connect_raises_the_primary_error(
    network, resource, tmp_path
):
    network.failures[PRIMARY + "/a.txt"] = URLError("primary down")
    network.failures[MIRROR + "/a.txt"] = URLError("mirror down")
    with pytest.raises(ValueError, match="primary down"):
        _download()
    assert not _saved(tmp_path).exists()


def test_without_mirrors_the_primary_error_propagates(network, resource):
    del resource["mirrors"]
    with pytest.raises(ValueError, match="unreachable"):
        _download()
    assert network.requested == [PRIMARY + "/a.txt"]


def test_download_url_passes_a_timeout_and_reports_it(network, tmp_path):
    network.failures[PRIMARY + "/a.txt"] = socket.timeout("timed out")
    with pytest.raises(ValueError, match="within 5 seconds"):
        access.download_url(
            PRIMARY + "/a.txt", dir_name=str(tmp_path), timeout=5
        )
    assert network.timeouts == [5]


def test_download_url_default_timeout(network, tmp_path):
    network.served[PRIMARY + "/a.txt"] = FakeResponse(b"x")
    access.download_url(PRIMARY + "/a.txt", dir_name=str(tmp_path))
    assert network.timeouts == [access.DEFAULT_DOWNLOAD_TIMEOUT]
    assert access.DEFAULT_DOWNLOAD_TIMEOUT == 60


def test_dirs_branch_falls_back(network, monkeypatch, tmp_path):
    monkeypatch.setitem(
        access.data_resources,
        "fake_dirs",
        {
            "citation": "",
            "details": "test",
            "license": None,
            "size": None,
            "urls": [PRIMARY],
            "dirs": [["d1"]],
            "files": [["a.txt"]],
            "mirrors": {PRIMARY: [MIRROR]},
        },
    )
    network.served[MIRROR + "/d1/a.txt"] = FakeResponse(b"mirror bytes")
    access.download_data("fake_dirs", prompt=lambda message: True)
    assert (tmp_path / "fake_dirs" / "d1" / "a.txt").read_bytes() == b"mirror bytes"


def test_suffices_branch_falls_back(network, monkeypatch, tmp_path):
    monkeypatch.setitem(
        access.data_resources,
        "fake_suffices",
        {
            "citation": "",
            "details": "test",
            "license": None,
            "size": None,
            "urls": [PRIMARY],
            "files": [["a.txt"]],
            "suffices": [["?raw=1"]],
            "mirrors": {PRIMARY: [MIRROR]},
        },
    )
    network.served[MIRROR + "/a.txt?raw=1"] = FakeResponse(b"mirror bytes")
    access.download_data("fake_suffices", prompt=lambda message: True)
    assert (tmp_path / "fake_suffices" / "a.txt").read_bytes() == b"mirror bytes"


def test_cmu_files_map_to_the_datasets_mirror(network, monkeypatch, tmp_path):
    """Subject 35's per-subject URLs fall back to datasets_mirror."""
    resource = access.cmu_urls_files(([35], [["01"]]))
    assert resource["urls"] == ["http://mocap.cs.cmu.edu/subjects/35/"]
    assert resource["files"] == [["35.asf", "35_01.amc"]]

    full = access.data_resources["cmu_mocap_full"]
    primary = os.path.join(resource["urls"][0], "35_01.amc")
    assert access.mirror_urls(primary, full["mirrors"]) == [
        "https://github.com/lawrennd/datasets_mirror/raw/main/cmu_mocap/subjects/35/35_01.amc"
    ]


def test_cmu_download_uses_the_mirror_when_cmu_is_down(network, monkeypatch, tmp_path):
    """cmu_mocap_full copies keep their mirrors, so a per-subject download falls back."""
    resource = access.cmu_urls_files(([35], [["01"]]))
    entry = access.data_resources["cmu_mocap_full"].copy()
    entry.update(files=resource["files"], urls=resource["urls"], license=None)
    monkeypatch.setitem(access.data_resources, "cmu_mocap", entry)
    base = "https://github.com/lawrennd/datasets_mirror/raw/main/cmu_mocap/subjects/35/"
    network.served[base + "35.asf"] = FakeResponse(b"skeleton")
    network.served[base + "35_01.amc"] = FakeResponse(b"motion")
    access.download_data("cmu_mocap", prompt=lambda message: True)
    assert (tmp_path / "cmu_mocap" / "35.asf").read_bytes() == b"skeleton"
    assert (tmp_path / "cmu_mocap" / "35_01.amc").read_bytes() == b"motion"


def test_json_and_yaml_agree_on_cmu_mirrors():
    """Compare just the cmu_mocap_full block: the rest of the YAML file does not
    parse as a whole (see backlog/infrastructure/2026-12-24_data-resources-yml-does-not-parse.md)."""
    here = os.path.dirname(access.__file__)
    with open(os.path.join(here, "data_resources.json")) as f:
        from_json = json.load(f)["cmu_mocap_full"]
    with open(os.path.join(here, "data_resources.yml")) as f:
        lines = f.read().splitlines()
    start = lines.index("- name: cmu_mocap_full")
    end = next(
        i for i in range(start + 1, len(lines)) if lines[i].startswith("- name:")
    )
    from_yaml = yaml.safe_load("\n".join(lines[start:end]))[0]
    assert from_json["mirrors"]
    assert from_yaml["mirrors"] == from_json["mirrors"]
    assert from_yaml["urls"] == from_json["urls"]
