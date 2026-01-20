from fastapi import FastAPI
from pydantic import BaseModel
from joblib import load
from features import extract_features_from_text
import numpy as np

app = FastAPI(title="CPI Defect Predictor", version="0.0.1")
clf = load("model.joblib")

class Snippet(BaseModel):
    text: str

@app.post("/predict")
def predict(snippet: Snippet):
    f = extract_features_from_text(snippet.text)
    X = np.array([[f["loc"], f["avg_line_len"], f["keywords"], f["braces"], f["nesting_hint"]]])
    proba_vec = clf.predict_proba(X)[0]
    # Handle binary or multi-class robustly
    if getattr(clf, "classes_", None) is not None:
        # pick probability of the "1" class if present; else max prob
        try:
            one_idx = int(np.where(clf.classes_ == 1)[0][0])
            prob = float(proba_vec[one_idx])
        except Exception:
            prob = float(np.max(proba_vec))
    else:
        # Fallback: try to interpret as a score and normalize
        prob = float(proba_vec if np.isscalar(proba_vec) else np.max(proba_vec))

    # Clamp to [0,1] and fix accidental % scale
    if prob > 1.0 and prob <= 100.0:
        prob = prob / 100.0
    prob = max(0.0, min(1.0, prob))
    return {"prob": prob, "label": int(prob >= 0.5), "features": f}