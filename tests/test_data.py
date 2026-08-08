import numpy as np

from mnfs.data import split_and_scale


def test_split_preserves_all_rows_and_features():
    x = np.arange(400, dtype=np.float32).reshape(100, 4)
    y = np.array([0, 1] * 50)
    split = split_and_scale(x, y)
    assert len(split.y_train) + len(split.y_val) + len(split.y_test) == 100
    assert split.x_train.shape[1] == 4
