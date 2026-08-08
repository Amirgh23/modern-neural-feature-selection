from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neural_network import MLPClassifier


@dataclass(frozen=True)
class SelectionResult:
    indices: list[int]
    score: float
    history: list[float]


def _score(mask: np.ndarray, x: np.ndarray, y: np.ndarray, seed: int) -> float:
    indices = np.flatnonzero(mask)
    if not len(indices):
        return -1.0
    classifier = MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=200, early_stopping=True,
                               random_state=seed)
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed)
    accuracy = cross_val_score(classifier, x[:, indices], y, cv=cv, scoring="accuracy").mean()
    return float(accuracy - 0.01 * len(indices) / x.shape[1])


def select_features(x: np.ndarray, y: np.ndarray, particles: int = 12, iterations: int = 15,
                    seed: int = 42) -> SelectionResult:
    """Binary PSO maximizing CV accuracy while lightly penalizing feature count."""
    rng = np.random.default_rng(seed)
    n_features = x.shape[1]
    positions = rng.random((particles, n_features))
    velocities = np.zeros_like(positions)
    masks = positions >= 0.5
    scores = np.array([_score(mask, x, y, seed) for mask in masks])
    personal_positions, personal_scores = positions.copy(), scores.copy()
    best_index = int(np.argmax(scores))
    global_position, global_score = positions[best_index].copy(), float(scores[best_index])
    history = [global_score]

    for _ in range(iterations):
        r1, r2 = rng.random(positions.shape), rng.random(positions.shape)
        velocities = 0.72 * velocities + 1.49 * r1 * (personal_positions - positions)
        velocities += 1.49 * r2 * (global_position - positions)
        positions = 1.0 / (1.0 + np.exp(-(positions + velocities)))
        masks = positions >= rng.random(positions.shape)
        scores = np.array([_score(mask, x, y, seed) for mask in masks])
        improved = scores > personal_scores
        personal_positions[improved], personal_scores[improved] = positions[improved], scores[improved]
        best_index = int(np.argmax(personal_scores))
        if personal_scores[best_index] > global_score:
            global_position, global_score = personal_positions[best_index].copy(), float(personal_scores[best_index])
        history.append(global_score)

    return SelectionResult(np.flatnonzero(global_position >= 0.5).tolist(), global_score, history)
