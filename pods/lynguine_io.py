"""Lynguine IO plugins for pods dataset specifications (CIP-0009)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd
import scipy.io

from lynguine.access.io_types import register_io_type


def _full_path(details):
    directory = details.get("directory") or ""
    filename = details["filename"]
    if os.path.isabs(filename):
        return filename
    return os.path.join(directory, filename)


def read_della_gatta_mat(details):
    """Read DellaGattadata.mat into a time column plus one column per gene."""
    mat = scipy.io.loadmat(_full_path(details))
    time = np.double(mat["timepoints"]).reshape(-1)
    exprs = np.asarray(mat["exprs_tp53_RMA"], dtype=float)
    data = {"time": time}
    for index in range(exprs.shape[1]):
        data[f"g{index}"] = exprs[:, index]
    return pd.DataFrame(data)


register_io_type("pods_della_gatta_mat", read=read_della_gatta_mat)
