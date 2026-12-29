from pathlib import Path
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = Path("backend/models/revenue_lr.joblib")

def test_revenue_model_loads_and_predicts():
    assert MODEL_PATH.exists()
    model = joblib.load(MODEL_PATH)
    df = pd.DataFrame([{"lag_1": 1200.0, "lag_2": 1100.0, "roll_mean_3": 1150.0}])
    pred = model.predict(df)
    assert len(pred) == 1 and np.isfinite(pred[0])
