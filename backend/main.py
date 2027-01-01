from pathlib import Path
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import pandas as pd
from fastapi import Query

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

DATA_PATH = Path(__file__).resolve().parent / "data" / "transactions.csv"

def _load_transactions_df() -> pd.DataFrame:
    if not DATA_PATH.exists():
        return pd.DataFrame(columns=["invoice", "category", "description", "quantity", "unit_price", "revenue", "date", "country", "is_cancelled"])

    df = pd.read_csv(DATA_PATH)
    df = df.rename(columns={
        "Invoice": "invoice",
        "StockCode": "category",
        "Description": "description",
        "Quantity": "quantity",
        "Price": "unit_price",
        "InvoiceDate": "date",
        "Country": "country",
    })
    for col in ("invoice", "category", "description", "country"):
        df[col] = df.get(col, "").fillna("").astype(str).str.strip()
    for col in ("quantity", "unit_price"):
        df[col] = pd.to_numeric(df.get(col, 0.0), errors="coerce").fillna(0.0)

    df["date_parsed"] = pd.to_datetime(df.get("date", ""), errors="coerce")
    df["date"] = df["date_parsed"].dt.strftime("%Y-%m-%d").fillna("")
    df["is_cancelled"] = df["invoice"].str.upper().str.startswith("C")
    df["revenue"] = (df["quantity"] * df["unit_price"]).where(~df["is_cancelled"], 0.0)
    return df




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
def get_kpis(category: Optional[str] = None):
    df = _load_transactions_df()
    if df.empty:
        raise HTTPException(status_code=404, detail="transactions.csv not found")

    sales_df = df[~df["is_cancelled"]].copy()
    if category:
        sales_df = sales_df[sales_df["category"].str.lower() == category.strip().lower()]

    total_revenue = float(sales_df["revenue"].sum())
    total_transactions = int(sales_df["invoice"].nunique())
    avg_order_value = float(total_revenue / total_transactions) if total_transactions else 0.0
    top_category = (
        sales_df.groupby("category")["revenue"].sum().sort_values(ascending=False).index[0]
        if not sales_df.empty else None
    )

    return {
        "total_revenue": round(total_revenue, 2),
        "total_transactions": total_transactions,
        "avg_order_value": round(avg_order_value, 2),
        "top_category": top_category,
        "scope_note": "Revenue-only KPIs; cancelled C-invoices excluded.",
    }

@app.get("/api/transactions")
def get_transactions(
    search: str = "",
    category: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
):
    df = _load_transactions_df()
    if category:
        df = df[df["category"].str.lower() == category.strip().lower()]
    if search:
        q = search.strip().lower()
        df = df[
            df["invoice"].str.lower().str.contains(q, na=False)
            | df["description"].str.lower().str.contains(q, na=False)
            | df["country"].str.lower().str.contains(q, na=False)
        ]

    total = int(len(df))
    start = (page - 1) * page_size
    end = start + page_size
    cols = ["invoice", "date", "category", "description", "quantity", "unit_price", "revenue", "country", "is_cancelled"]
    return {
        "items": df.iloc[start:end][cols].to_dict(orient="records"),
        "total": total,
        "page": page,
        "page_size": page_size,
    }
