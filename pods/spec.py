"""Load pods datasets from YAML specifications through lynguine (CIP-0009)."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import yaml

from . import access
from . import util

SPEC_DIR = Path(__file__).resolve().parent / "specs"
CATALOGUE_PATH = Path(__file__).resolve().parent / "data_resources.json"


def lynguine_ready():
    """True when the installed lynguine can materialise pods catalogues."""
    try:
        from lynguine.access.download import SUPPORTED_REMOTE_TYPES
    except ImportError:
        return False
    return "data_resources" in SUPPORTED_REMOTE_TYPES


def spec_path(name):
    path = SPEC_DIR / f"{name}.yml"
    if not path.is_file():
        raise FileNotFoundError(f"No pods specification for {name!r}: {path}")
    return path


def load_specification(name):
    with spec_path(name).open(encoding="utf-8") as handle:
        spec = yaml.safe_load(handle)
    if not isinstance(spec, dict):
        raise ValueError(f"Specification {name!r} must be a mapping")
    return spec


def _parameter_values(spec, overrides):
    declared = spec.get("parameters") or {}
    unknown = set(overrides) - set(declared)
    if unknown:
        names = ", ".join(sorted(unknown))
        raise TypeError(f"Unexpected specification parameters: {names}")
    values = {}
    for key, meta in declared.items():
        if key in overrides:
            values[key] = overrides[key]
        elif isinstance(meta, dict) and "default" in meta:
            values[key] = meta["default"]
        else:
            raise ValueError(f"Specification parameter {key!r} has no value")
        allowed = meta.get("allowed") if isinstance(meta, dict) else None
        if allowed is not None and values[key] not in allowed:
            raise ValueError(
                f"Specification parameter {key!r} value {values[key]!r} "
                f"is not in {allowed!r}"
            )
    return values


def _column_array(frame, columns):
    array = frame.loc[:, list(columns)].to_numpy()
    if array.ndim == 1:
        array = array[:, None]
    return array


def _role_array(frame, role, parameters):
    if isinstance(role, list):
        return _column_array(frame, role)
    if not isinstance(role, dict):
        raise ValueError(f"Role must be a list of columns or a mapping, got {role!r}")
    prefix = role.get("prefix")
    if not prefix:
        raise ValueError("Role mapping needs a column prefix")
    columns = [name for name in frame.columns if str(name).startswith(prefix)]
    columns.sort(key=lambda name: int(str(name)[len(prefix) :]))
    select_parameter = role.get("select_parameter")
    if select_parameter is not None:
        selected = parameters.get(select_parameter)
        if selected is not None:
            return _column_array(frame, [f"{prefix}{int(selected)}"])
    return _column_array(frame, columns)


def _returns(spec, parameters):
    extra = {}
    for key, value in (spec.get("returns") or {}).items():
        if isinstance(value, dict) and "parameter" in value:
            extra[key] = parameters[value["parameter"]]
        else:
            extra[key] = value
    return extra


def load_frame(name, data_set=None, **overrides):
    """Return the lynguine/pandas table for a specification."""
    from lynguine.assess.data import CustomDataFrame
    from lynguine.config.interface import Interface

    spec = load_specification(name)
    parameters = _parameter_values(spec, overrides)
    catalogue_name = data_set or spec.get("catalogue") or spec["name"]
    cache_dir = os.path.join(access.DATAPATH, catalogue_name)
    os.makedirs(access.DATAPATH, exist_ok=True)

    item = dict(spec["input"])
    item["directory"] = cache_dir
    item["remote"] = {
        "type": "data_resources",
        "name": catalogue_name,
        "catalogue": str(CATALOGUE_PATH),
    }

    package_dir = str(Path(__file__).resolve().parent)
    interface = Interface(
        {
            "overide_manual_authorize": bool(access.overide_manual_authorize),
            "plugins": list(spec.get("plugins") or []),
            "parameters": parameters,
            "input": item,
        },
        directory=package_dir,
        user_file=f"{name}.yml",
        allowed_roots=[package_dir, os.path.abspath(access.DATAPATH), cache_dir],
    )
    frame = CustomDataFrame.from_flow(interface).to_pandas()

    shuffle = spec.get("shuffle")
    if shuffle:
        seed = parameters[shuffle["seed_parameter"]]
        frame = frame.reset_index(drop=True)
        np.random.seed(seed=seed)
        frame = frame.reindex(util.permute(frame.shape[0]))
    return spec, parameters, catalogue_name, frame


def load_dataset(name, data_set=None, **overrides):
    """Load a specification and return the pods dictionary."""
    spec, parameters, catalogue_name, frame = load_frame(
        name, data_set=data_set, **overrides
    )
    data = {}
    roles = spec.get("roles") or {}
    casts = spec.get("cast") or {}
    for key, role in roles.items():
        array = _role_array(frame, role, parameters)
        dtype = casts.get(key)
        if dtype is not None:
            array = array.astype(dtype, copy=False)
        data[key] = array
    data.update(_returns(spec, parameters))
    return access.data_details_return(data, catalogue_name)


def load_if_ready(name, data_set=None, **overrides):
    """Load through lynguine when available; otherwise return None."""
    if not lynguine_ready():
        return None
    if not spec_path(name).is_file():
        return None
    return load_dataset(name, data_set=data_set, **overrides)
