"""Tests for the Kalinka et al. (2010) D. melanogaster expression dataset."""
from __future__ import absolute_import

from pathlib import Path
from unittest import mock

import numpy as np
import pytest

import pods

# Prefer a sibling datasets_mirror checkout or root CSV drop for offline runs;
# CI falls back to downloading from the published mirror.
_ODS_ROOT = Path(__file__).resolve().parents[2]
_FIXTURE_CANDIDATES = [
    _ODS_ROOT.parent / "datasets_mirror" / "kalinka09_mel",
    _ODS_ROOT,
]


def _find_source_dir():
    for candidate in _FIXTURE_CANDIDATES:
        expr = candidate / "kalinka09_mel.csv"
        pdata = candidate / "kalinka09_mel_pdata.csv"
        if expr.is_file() and pdata.is_file():
            return candidate
    return None


@pytest.fixture
def kalinka_datapath(tmp_path, monkeypatch):
    """Isolate DATAPATH; seed from local CSVs when present."""
    cache = tmp_path / "datasets"
    cache.mkdir(parents=True)
    monkeypatch.setattr(pods.access, "DATAPATH", str(cache))
    monkeypatch.setattr(pods.datasets, "DATAPATH", str(cache))

    source = _find_source_dir()
    if source is not None:
        dest = cache / "kalinka09_mel"
        dest.mkdir(parents=True)
        for name in ("kalinka09_mel.csv", "kalinka09_mel_pdata.csv"):
            (dest / name).write_bytes((source / name).read_bytes())
    return cache


def test_kalinka09_mel_catalogue_points_at_mirror():
    resource = pods.access.data_resources["kalinka09_mel"]
    assert "datasets_mirror" in resource["urls"][0]
    assert "kalinka09_mel" in resource["urls"][0]
    assert resource["files"][0] == ["kalinka09_mel.csv", "kalinka09_mel_pdata.csv"]
    assert resource["size"] == 2825952
    assert "Kalinka" in (resource.get("citation") or "")


@pytest.mark.network
def test_kalinka09_mel_load_and_shape(kalinka_datapath):
    """Load from local seed when available; otherwise download from mirror."""
    if pods.access.data_available("kalinka09_mel"):
        with mock.patch.object(
            pods.access, "download_data", side_effect=AssertionError("network")
        ):
            data = pods.datasets.kalinka09_mel()
    else:
        with mock.patch("builtins.input", return_value="Y"):
            data = pods.datasets.kalinka09_mel()

    assert data["Y"].shape == (3590, 56)
    assert data["X"].shape == (56, 2)
    assert len(data["gene_names"]) == 3590
    assert data["replicates"].shape == (56,)
    assert data["times"].shape == (56,)
    assert set(np.unique(data["replicates"]).astype(int).tolist()) == set(range(1, 9))
    assert "Kalinka" in (data.get("citation") or "")


@pytest.mark.network
def test_kalinka09_mel_normalize_mean_centres_genes(kalinka_datapath):
    if pods.access.data_available("kalinka09_mel"):
        with mock.patch.object(
            pods.access, "download_data", side_effect=AssertionError("network")
        ):
            data = pods.datasets.kalinka09_mel(normalize=True)
    else:
        with mock.patch("builtins.input", return_value="Y"):
            data = pods.datasets.kalinka09_mel(normalize=True)

    means = data["Y"].mean(axis=1)
    assert np.allclose(means, 0.0, atol=1e-10)
