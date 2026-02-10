# CPI Defect Predictor

<div align="center">

**Real-time defect risk scoring, directly in your editor — powered by lightweight ML**

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![VS Code](https://img.shields.io/badge/VS%20Code-Extension-007ACC?style=flat-square&logo=visualstudiocode&logoColor=white)](https://code.visualstudio.com)
[![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

</div>

---

## What Is This?

CPI Defect Predictor is a **VS Code extension + local ML inference server** that scores your code for defect risk on every save — with zero cloud dependency, zero language lock-in, and a model small enough to run on any dev machine.

It uses a **Logistic Regression** model trained on language-agnostic code features. Fast, explainable, and tunable.

> No black-box APIs. No telemetry. Just a risk score in your status bar.

---

## How It Works

```
You save a file
      │
      ▼
VS Code Extension
  (extension.ts)
      │  POST /predict  { "text": "<file contents>" }
      ▼
Local FastAPI Server
  (server.py · 127.0.0.1:5010)
      │
      ▼
Feature Extraction
  (features.py)
  · cyclomatic complexity proxy
  · line count, nesting depth
  · comment ratio, identifier length
  · language-agnostic, fast
      │
      ▼
Logistic Regression Model
  (trained via train.py)
      │
      ▼
Risk Score  0.0 → 1.0
      │
      ├─ score < threshold ──► ✅ Status bar: "Risk: 12%"
      └─ score ≥ threshold ──► ⚠️  Warning diagnostic shown in editor
```

---

## Project Structure

```
cpi-defect-predictor/
├── ml/
│   ├── data/
│   │   └── sample.csv          # Training data (swap with real dataset)
│   ├── features.py             # Feature extraction logic
│   ├── train.py                # Model training + serialization
│   └── server.py               # FastAPI inference endpoint
└── extension/
    ├── package.json            # Extension manifest + VS Code config
    └── src/
        └── extension.ts        # Extension logic + status bar + diagnostics
```

---

## Quickstart

### Step 1 — Train the model

```bash
cd ml
python -m venv .venv

# Activate the virtual environment
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows

pip install pandas scikit-learn joblib fastapi uvicorn
python train.py
```

This writes the serialized model to `ml/model.joblib`.

---

### Step 2 — Start the inference server

```bash
uvicorn server:app --host 127.0.0.1 --port 5010 --reload
```

Verify it's running with a quick smoke test:

```bash
curl -X POST http://127.0.0.1:5010/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"def foo():\n    if True:\n        return 1"}'
```

Expected response:

```json
{ "risk": 0.14 }
```

---

### Step 3 — Build and launch the extension

```bash
cd ../extension
npm install
npm run build
```

Open the `extension/` folder in VS Code and press **F5** to launch the Extension Development Host.

---

### Step 4 — Use it

Open any code file and save it. The extension will:

1. Send the file contents to the local inference server
2. Display the risk score in the **status bar** (e.g. `⚡ Risk: 43%`)
3. Surface a **warning diagnostic** in the Problems panel if the score exceeds your threshold

---

## Configuration

In VS Code Settings (`Ctrl+,`), search for **CPI Defect Predictor**:

| Setting | Default | Description |
|---|---|---|
| `cpiDefectPredictor.threshold` | `0.65` | Risk score above which a warning is shown |
| `cpiDefectPredictor.serverUrl` | `http://127.0.0.1:5010` | Inference server address |

---

## Feature Set

Features are extracted in `features.py` and are **language-agnostic** by design — they work on any text-based source file:

| Feature | Description |
|---|---|
| Line count | Total lines in the file |
| Nesting depth | Max indentation level (proxy for cyclomatic complexity) |
| Comment ratio | Ratio of comment lines to total lines |
| Avg identifier length | Proxy for naming clarity |
| Blank line ratio | Structural spacing patterns |

> Keeping features small keeps inference fast and the model interpretable.

---

## Bringing Your Own Data

The model ships with `ml/data/sample.csv` for demonstration. To train on real defect data:

1. Replace `sample.csv` with your dataset. Required columns:

```
text,label
"def foo(): ...",0
"def bar(): ...",1
```

Where `label` is `1` for defective, `0` for clean.

2. Re-run `python train.py` to retrain and serialize the updated model.
3. Restart the inference server — no extension changes needed.

---

## Performance Notes

- Model size is intentionally kept small (Logistic Regression, few features)
- Inference is synchronous and typically completes in **< 5ms** locally
- The server runs on loopback only — no network exposure
- No file contents leave your machine

---

## Roadmap

- [x] Logistic Regression baseline model
- [x] Language-agnostic feature extraction
- [x] FastAPI inference server
- [x] VS Code status bar + diagnostic integration
- [x] Configurable threshold via VS Code Settings
- [ ] Additional models (Random Forest, Gradient Boosting)
- [ ] Per-language feature profiles
- [ ] Inline gutter annotations for high-risk lines
- [ ] Model confidence interval display
- [ ] Auto-restart server from extension command palette

---

<div align="center">

No cloud. No telemetry. Just signal where you need it.

</div>
