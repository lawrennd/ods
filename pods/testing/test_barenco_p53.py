"""Tests for the Barenco et al. (2006) p53 five-gene extract."""
from __future__ import absolute_import

from pathlib import Path
from unittest import mock

import numpy as np
import pytest

import pods

_ODS_ROOT = Path(__file__).resolve().parents[2]
_FIXTURE_CANDIDATES = [
    _ODS_ROOT.parent / "datasets_mirror" / "barenco_p53",
    Path("/Users/neil/lawrennd/datasets_mirror/barenco_p53"),
]


def _find_source_dir():
    required = ("Y.csv", "Yvar.csv", "genes.csv", "times.csv", "scale.csv")
    for candidate in _FIXTURE_CANDIDATES:
        if all((candidate / name).is_file() for name in required):
            return candidate
    return None


@pytest.fixture
def barenco_datapath(tmp_path, monkeypatch):
    """Isolate DATAPATH; seed from local mirror CSVs when present."""
    cache = tmp_path / "datasets"
    cache.mkdir(parents=True)
    monkeypatch.setattr(pods.access, "DATAPATH", str(cache))
    monkeypatch.setattr(pods.datasets, "DATAPATH", str(cache))

    source = _find_source_dir()
    if source is not None:
        dest = cache / "barenco_p53"
        dest.mkdir(parents=True)
        for path in source.iterdir():
            if path.is_file():
                (dest / path.name).write_bytes(path.read_bytes())
    return cache


def test_barenco_p53_catalogue_points_at_mirror():
    resource = pods.access.data_resources["barenco_p53"]
    assert "datasets_mirror" in resource["urls"][0]
    assert "barenco_p53" in resource["urls"][0]
    assert "Y.csv" in resource["files"][0]
    assert resource["size"] == 8933
    assert "Barenco" in (resource.get("citation") or "")


@pytest.mark.network
def test_barenco_p53_load_and_shape(barenco_datapath):
    if pods.access.data_available("barenco_p53"):
        with mock.patch.object(
            pods.access, "download_data", side_effect=AssertionError("network")
        ):
            data = pods.datasets.barenco_p53()
    else:
        with mock.patch("builtins.input", return_value="Y"):
            data = pods.datasets.barenco_p53()

    assert data["Y"].shape == (21, 5)
    assert data["Yvar"].shape == (21, 5)
    assert data["times"].shape == (7,)
    assert list(data["times"]) == [0, 2, 4, 6, 8, 10, 12]
    assert len(data["gene_names"]) == 5
    assert data["p21_index"] == 3
    assert data["gene_names"][3] in ("CIp1/p21", "p21")
    assert len(data["Y_reps"]) == 3
    assert data["Y_reps"][0].shape == (7, 5)
    assert "Barenco" in (data.get("citation") or "")


def test_barenco_p53_pool_replicates(barenco_datapath):
    if not pods.access.data_available("barenco_p53"):
        pytest.skip("barenco_p53 fixtures not seeded")
    with mock.patch.object(
        pods.access, "download_data", side_effect=AssertionError("network")
    ):
        data = pods.datasets.barenco_p53(pool_replicates=True)
    assert data["Y"].shape == (7, 5)
    assert data["Yvar"].shape == (7, 5)
    assert np.allclose(
        data["Y"],
        np.mean(np.stack(data["Y_reps"], axis=0), axis=0),
    )
