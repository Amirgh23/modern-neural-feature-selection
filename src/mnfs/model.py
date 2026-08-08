from __future__ import annotations

import random
from dataclasses import dataclass

import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


class BiLSTMClassifier(nn.Module):
    def __init__(self, feature_count: int, hidden_size: int = 64) -> None:
        super().__init__()
        self.lstm = nn.LSTM(1, hidden_size, batch_first=True, bidirectional=True)
        self.classifier = nn.Sequential(nn.Dropout(0.2), nn.Linear(hidden_size * 2, 1))
        self.feature_count = feature_count

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        sequence = x.view(-1, self.feature_count, 1)
        output, _ = self.lstm(sequence)
        return self.classifier(output[:, -1]).squeeze(1)


@dataclass(frozen=True)
class TrainResult:
    metrics: dict[str, float]
    history: list[float]


def train_bilstm(x_train: np.ndarray, y_train: np.ndarray, x_val: np.ndarray, y_val: np.ndarray,
                 x_test: np.ndarray, y_test: np.ndarray, epochs: int = 50, seed: int = 42) -> TrainResult:
    """Train a BiLSTM and return validation loss history plus held-out test metrics."""
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = BiLSTMClassifier(x_train.shape[1]).to(device)
    loader = DataLoader(TensorDataset(torch.from_numpy(x_train), torch.from_numpy(y_train.astype(np.float32))),
                        batch_size=64, shuffle=True)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    criterion = nn.BCEWithLogitsLoss()
    best_state, best_loss, history = None, float("inf"), []
    patience = 10
    remaining_patience = patience
    for _ in range(epochs):
        model.train()
        for features, labels in loader:
            optimizer.zero_grad()
            loss = criterion(model(features.to(device)), labels.to(device))
            loss.backward(); optimizer.step()
        model.eval()
        with torch.no_grad():
            validation_loss = criterion(model(torch.from_numpy(x_val).to(device)),
                                        torch.from_numpy(y_val.astype(np.float32)).to(device)).item()
        history.append(float(validation_loss))
        if validation_loss < best_loss:
            best_loss, remaining_patience = validation_loss, patience
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
        else:
            remaining_patience -= 1
            if remaining_patience == 0: break
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        probabilities = torch.sigmoid(model(torch.from_numpy(x_test).to(device))).cpu().numpy()
    predictions = (probabilities >= 0.5).astype(np.int64)
    return TrainResult({"accuracy": float(accuracy_score(y_test, predictions)),
                        "f1": float(f1_score(y_test, predictions)),
                        "roc_auc": float(roc_auc_score(y_test, probabilities))}, history)
