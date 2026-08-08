from __future__ import annotations

import argparse
import json
from pathlib import Path

from mnfs.data import load_mat_dataset, split_and_scale
from mnfs.model import train_bilstm
from mnfs.selection import select_features


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Modern Neural Feature Selection")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "select", "train"):
        command = subparsers.add_parser(name)
        command.add_argument("--data", type=Path, default=Path("data/dataset.mat"))
    select = subparsers.choices["select"]
    select.add_argument("--particles", type=int, default=12); select.add_argument("--iterations", type=int, default=15)
    train = subparsers.choices["train"]
    train.add_argument("--features", type=Path); train.add_argument("--epochs", type=int, default=50)
    args = parser.parse_args()
    x, y = load_mat_dataset(args.data)
    if args.command == "inspect":
        print(json.dumps({"samples": len(y), "features": x.shape[1], "class_counts": {str(k): int((y == k).sum()) for k in sorted(set(y))}}, indent=2)); return
    if args.command == "select":
        result = select_features(x, y, args.particles, args.iterations)
        payload = {"selected_indices": result.indices, "selected_count": len(result.indices), "score": result.score, "history": result.history}
        _write_json(Path("artifacts/selected_features.json"), payload); print(json.dumps(payload, indent=2)); return
    split = split_and_scale(x, y)
    if args.features:
        indices = json.loads(args.features.read_text(encoding="utf-8"))["selected_indices"]
        if not indices: raise ValueError("Feature file does not contain a selected feature.")
        split = type(split)(*(array[:, indices] if array.ndim == 2 else array for array in split.__dict__.values()))
    result = train_bilstm(
        split.x_train, split.y_train, split.x_val, split.y_val, split.x_test, split.y_test,
        epochs=args.epochs,
    )
    payload = {"metrics": result.metrics, "validation_loss": result.history, "author": "Amirreza Ghafarian"}
    _write_json(Path("artifacts/training_report.json"), payload); print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
