"""CIP-0009 pilot datasets loaded through lynguine specifications."""
from __future__ import absolute_import

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import scipy.io

import pods
from pods import spec

pytestmark = pytest.mark.skipif(
    not spec.lynguine_ready(),
    reason="lynguine with remote.type data_resources is required",
)

_ODS_ROOT = Path(__file__).resolve().parents[2]
_CACHE = Path.home() / "ods_data_cache"
_MIRROR = _ODS_ROOT.parent / "datasets_mirror"


def _source_dir(name):
    for root in (_CACHE, _MIRROR):
        candidate = root / name
        if candidate.is_dir():
            return candidate
    return None


def _seed(cache, dataset, filenames):
    source = _source_dir(dataset)
    if source is None:
        pytest.skip(f"No local files for {dataset}")
    dest = cache / dataset
    dest.mkdir(parents=True, exist_ok=True)
    missing = []
    for filename in filenames:
        src = source / filename
        if not src.is_file():
            missing.append(filename)
            continue
        target = dest / filename
        if not target.exists():
            target.write_bytes(src.read_bytes())
    if missing:
        pytest.skip(f"Missing {dataset} files: {missing}")
    return dest


@pytest.fixture
def datapath(tmp_path, monkeypatch):
    cache = tmp_path / "datasets"
    cache.mkdir()
    monkeypatch.setattr(pods.access, "DATAPATH", str(cache))
    monkeypatch.setattr(pods.datasets, "DATAPATH", str(cache))
    monkeypatch.setattr(pods.access, "overide_manual_authorize", True)
    return cache


def _assert_array(actual, expected):
    np.testing.assert_array_equal(actual.shape, expected.shape)
    assert actual.dtype == expected.dtype
    np.testing.assert_allclose(actual, expected)


def test_bmi_steps_matches_pods_0120(datapath):
    _seed(datapath, "bmi_steps", ["steps-bmi-data.csv"])
    data = pods.datasets.bmi_steps()
    table = pd.read_csv(datapath / "bmi_steps" / "steps-bmi-data.csv")
    expected_x = np.hstack(
        (table["steps"].values[:, np.newaxis], table["bmi"].values[:, np.newaxis])
    )
    expected_y = table["gender"].values[:, None]
    assert data["X"].shape[0] == 682
    _assert_array(data["X"], expected_x)
    _assert_array(data["Y"], expected_y)
    assert data["covariates"] == ["steps", "bmi"]
    assert data["response"] == ["gender"]
    assert data["citation"] == pods.access.data_resources["bmi_steps"]["citation"]


def test_olympic_marathon_men_matches_pods_0120(datapath):
    _seed(datapath, "olympic_marathon_men", ["olympicMarathonTimes.csv"])
    data = pods.datasets.olympic_marathon_men()
    olympics = np.genfromtxt(
        datapath / "olympic_marathon_men" / "olympicMarathonTimes.csv", delimiter=","
    )
    assert data["X"].shape[0] == 30
    _assert_array(data["X"], olympics[:, 0:1])
    _assert_array(data["Y"], olympics[:, 1:2])
    assert data["response"] == ["pace"]


def test_mcycle_matches_pods_0120_default_seed(datapath):
    _seed(datapath, "mcycle", ["motor.csv"])
    data = pods.datasets.mcycle()
    table = pd.read_csv(datapath / "mcycle" / "motor.csv")
    np.random.seed(seed=pods.datasets.default_seed)
    table = table.reindex(pods.util.permute(table.shape[0]))
    assert data["X"].shape[0] == 94
    _assert_array(data["X"], table["times"].values[:, None])
    _assert_array(data["Y"], table["accel"].values[:, None])
    assert data["response"] == ["acceleration"]


def test_mcycle_seed_changes_row_order(datapath):
    _seed(datapath, "mcycle", ["motor.csv"])
    first = pods.datasets.mcycle(seed=1)
    second = pods.datasets.mcycle(seed=2)
    assert first["X"].shape == second["X"].shape
    assert not np.array_equal(first["X"], second["X"])


def test_della_gatta_matches_pods_0120(datapath):
    _seed(datapath, "della_gatta", ["DellaGattadata.mat"])
    data = pods.datasets.della_gatta_TRP63_gene_expression()
    mat = scipy.io.loadmat(datapath / "della_gatta" / "DellaGattadata.mat")
    expected_x = np.double(mat["timepoints"])
    expected_y = mat["exprs_tp53_RMA"]
    assert data["X"].shape == (13, 1)
    assert data["Y"].shape == (13, 22690)
    _assert_array(data["X"], expected_x)
    _assert_array(data["Y"], expected_y)
    assert data["gene_number"] is None


def test_della_gatta_gene_number_selects_one_column(datapath):
    _seed(datapath, "della_gatta", ["DellaGattadata.mat"])
    data = pods.datasets.della_gatta_TRP63_gene_expression(gene_number=1)
    mat = scipy.io.loadmat(datapath / "della_gatta" / "DellaGattadata.mat")
    expected = mat["exprs_tp53_RMA"][:, 1][:, None]
    assert data["Y"].shape == (13, 1)
    _assert_array(data["Y"], expected)
    assert data["gene_number"] == 1


def test_specifications_are_mappings():
    for name in (
        "bmi_steps",
        "olympic_marathon_men",
        "mcycle",
        "della_gatta_TRP63_gene_expression",
    ):
        loaded = spec.load_specification(name)
        assert loaded["name"] == name
        assert "input" in loaded
        assert "roles" in loaded
        assert os.path.isfile(spec.spec_path(name))
