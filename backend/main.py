from pathlib import Path
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="StockPulse Lite API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = Path(__file__).resolve().parent / "models" / "revenue_lr.joblib"
DEFAULT_FEATURES = ["lag_1", "lag_2", "roll_mean_3"]


def _load_artifact(path: Path):
    loaded = joblib.load(path)
    if isinstance(loaded, dict):
        return loaded.get("model"), list(loaded.get("features") or DEFAULT_FEATURES)
    return loaded, DEFAULT_FEATURES


try:
    model, feature_names = _load_artifact(MODEL_PATH)
except Exception as e:
    model, feature_names = None, DEFAULT_FEATURES
    print(f"Warning: {e}")


class PredictRequest(BaseModel):
    lag_1: float = Field(..., ge=0)
    lag_2: float = Field(..., ge=0)
    roll_mean_3: float = Field(..., ge=0)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": hasattr(model, "predict"),
        "features": feature_names,
    }


@app.post("/predict")
def predict_revenue(payload: PredictRequest):
    if not hasattr(model, "predict"):
        raise HTTPException(status_code=503, detail="Model not loaded")
    row = {
        "lag_1": payload.lag_1,
        "lag_2": payload.lag_2,
        "roll_mean_3": payload.roll_mean_3,
    }
    try:
        import pandas as pd
        X = pd.DataFrame([[row.get(c, 0.0) for c in feature_names]], columns=feature_names)
    except Exception:
        import numpy as np
        X = np.array([[row.get(c, 0.0) for c in feature_names]])
    pred = float(model.predict(X)[0])
    return {
        "predicted_revenue": round(max(0.0, pred), 2),
        "features_used": feature_names,
        "inputs": payload.model_dump(),
        "note": "Revenue-only estimate from Online Retail II; no profit/margin claims.",
    }