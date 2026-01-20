# CPI Defect Predictor (VS Code + Lightweight ML)

Real-time, lightweight defect risk indicator in VS Code using a tiny ML model (Logistic Regression) and fast, language-agnostic features.

## Structure
```
cpi-defect-predictor/
├─ ml/
│  ├─ data/sample.csv
│  ├─ features.py
│  ├─ train.py
│  └─ server.py
└─ extension/
   ├─ package.json
   └─ src/extension.ts
```

## 1) Train the model
```bash
cd ml
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install pandas scikit-learn joblib fastapi uvicorn
python train.py
```

## 2) Run the local inference server
```bash
uvicorn server:app --host 127.0.0.1 --port 5010 --reload
```
(Optional) Quick test:
```bash
curl -X POST http://127.0.0.1:5010/predict -H "Content-Type: application/json" -d '{"text":"def foo():\n    if True:\n        return 1"}'
```

## 3) Build and run the VS Code extension
```bash
cd ../extension
npm install
npm run build
```
Then open `extension/` in VS Code and press **F5** to launch the Extension Development Host.

## 4) Use it
Open any code file and save it. You’ll see a status-bar risk percentage; if above the threshold (default 0.65), you’ll get a warning diagnostic.

## Notes
- Swap `ml/data/sample.csv` with a real dataset when you’re ready.
- To tune memory/latency, keep features small and models simple.
- You can change the threshold in VS Code Settings: *CPI Defect Predictor > Threshold*.
