import numpy as np

from mnfs.selection import select_features


def test_pso_returns_valid_feature_indices():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(60, 5)).astype(np.float32)
    y = (x[:, 0] + x[:, 1] > 0).astype(int)
    result = select_features(x, y, particles=3, iterations=1, seed=1)
    assert result.indices
    assert all(0 <= index < x.shape[1] for index in result.indices)
