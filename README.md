# Modern Neural Feature Selection

A clean, reproducible Python rewrite of the original MATLAB experiment by **Mojtaba Ghafarian** and **Amirreza Ghafarian**. It predicts a binary target from 41 normalized input features and provides two complete workflows:

**Authors:** Mojtaba Ghafarian, M.Sc. in Network Security and Cryptography, Imam Reza University, Mashhad; and Amirreza Ghafarian, M.Sc. Student in Artificial Intelligence and Robotics, Islamic Azad University.

- Particle Swarm Optimization (PSO) feature selection evaluated with a neural classifier.
- A PyTorch bidirectional LSTM (BiLSTM) classifier trained on all features or the selected subset.

## Highlights

- Python 3.10+ with typed, testable modules.
- Leakage-safe stratified train/validation/test splitting and scaling.
- Reproducible random seeds and JSON experiment reports.
- CPU-first PyTorch training with automatic CUDA use when available.
- A command-line interface suitable for local runs and CI.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

# Run PSO feature selection (a small, practical default configuration)
mnfs select --data data/dataset.mat --particles 12 --iterations 15

# Train the BiLSTM with the selected features
mnfs train --data data/dataset.mat --features artifacts/selected_features.json --epochs 50
```

Reports are written to `artifacts/`. The included dataset has 1,000 rows, 41 input columns, and a binary last-column target.

## Results dashboard

The finished run is presented in a dependency-free JavaScript dashboard at `web/index.html`.

```bash
python -m http.server 8080 --directory web
```

Then open `http://localhost:8080`. The dashboard contains the actual PSO selection and BiLSTM results generated for this project.

## Commands

```text
mnfs inspect --data data/dataset.mat
mnfs select  --data data/dataset.mat [--particles 12 --iterations 15]
mnfs train   --data data/dataset.mat [--features artifacts/selected_features.json --epochs 50]
```

`select` may take several minutes because every candidate subset is evaluated by cross-validation. Start with the defaults; increase particles and iterations for a more thorough search.

## Project layout

```text
src/mnfs/       application package
tests/          automated tests
data/           source MATLAB dataset
artifacts/      generated metrics and selected-feature files (ignored by Git)
```

## Quality checks

```bash
pytest
ruff check .
```

## Notes

This code treats the final dataset column as a binary classification label, matching its two observed values. The original MATLAB code reported regression-style MSE/"accuracy"; this rewrite uses classification metrics (accuracy, F1, ROC-AUC) to make the experiment statistically meaningful.

## License

MIT © 2026 Mojtaba Ghafarian and Amirreza Ghafarian
