from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


@dataclass(frozen=True)
class DataSplit:
    x_train: np.ndarray
    x_val: np.ndarray
    x_test: np.ndarray
    y_train: np.ndarray
    y_val: np.ndarray
    y_test: np.ndarray


def load_mat_dataset(path: str | Path) -> tuple[np.ndarray, np.ndarray]:
    """Load a MATLAB `dataset` matrix: features in all but the last column."""
    matrix = loadmat(path).get("dataset")
    if matrix is None or matrix.ndim != 2 or matrix.shape[1] < 2:
        raise ValueError("MAT file must contain a 2D 'dataset' matrix with features and target.")
    x = np.asarray(matrix[:, :-1], dtype=np.float32)
    y = np.asarray(matrix[:, -1], dtype=np.int64)
    if np.unique(y).size != 2:
        raise ValueError("This application expects a binary target in the final column.")
    return x, y


def split_and_scale(x: np.ndarray, y: np.ndarray, seed: int = 42) -> DataSplit:
    """Create a 70/15/15 stratified split and fit scaling on training data only."""
    x_train, x_remaining, y_train, y_remaining = train_test_split(
        x, y, test_size=0.30, stratify=y, random_state=seed
    )
    x_val, x_test, y_val, y_test = train_test_split(
        x_remaining, y_remaining, test_size=0.50, stratify=y_remaining, random_state=seed
    )
    scaler = StandardScaler().fit(x_train)
    return DataSplit(
        scaler.transform(x_train), scaler.transform(x_val), scaler.transform(x_test),
        y_train, y_val, y_test,
    )
