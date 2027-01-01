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
    
RAG_SOURCES_DIR = Path(__file__).resolve().parent / "docs" / "rag_sources"
BANNED_CLAIMS = ("profit", "margin", "cogs")


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)


def _load_rag_sources() -> dict[str, str]:
    sources: dict[str, str] = {}
    for name in ("retail_kpis.md", "ml_limitations.md"):
        file_path = RAG_SOURCES_DIR / name
        if file_path.exists():
            sources[name] = file_path.read_text(encoding="utf-8")
    return sources


def _contains_disallowed_claim(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in BANNED_CLAIMS)


@app.post("/ask")
def ask_rag(payload: AskRequest):
    sources = _load_rag_sources()
    if not sources:
        raise HTTPException(status_code=404, detail="RAG source files not found")

    q = payload.question.strip()
    if _contains_disallowed_claim(q):
        return {
            "question": q,
            "answer": "Profit, margin, aur COGS ka data is project mein grounded nahi hai; sirf Online Retail II revenue KPIs aur model limitations available hain.",
            "sources_used": list(sources.keys()),
        }

    snippets = []
    for name, content in sources.items():
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        snippets.append(f"[{name}] " + " ".join(lines[:4]))

    return {
        "question": q,
        "answer": " | ".join(snippets),
        "sources_used": list(sources.keys()),
    }
 
@app.get("/api/kpis")
def get_kpis():
    kpi_path = RAG_SOURCES_DIR / "retail_kpis.md"
    if not kpi_path.exists():
        raise HTTPException(status_code=404, detail="retail_kpis.md not found")
    return {
        "source": "retail_kpis.md",
        "raw_markdown": kpi_path.read_text(encoding="utf-8"),
        "note": "Transactions table ke liye abhi CSV dataset file backend mein موجود nahi hai.",
    }

    
@app.get("/api/transactions")
def get_transactions(
    search: str = "",
    category: str = "",
    page: int = 1,
    page_size: int = 20,
):
    return {
        "items": [],
        "total": 0,
        "page": page,
        "page_size": page_size,
        "filters": {"search": search, "category": category},
        "note": "Dataset CSV file abhi backend mein add nahi hui.",
    }

    
