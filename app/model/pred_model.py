import joblib
from pathlib import Path
import pandas as pd
MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"

class Prediction:
    def __init__(self, data: pd.DataFrame):
        self.data = data

    def model_pred(self):
        loaded_model = joblib.load(MODEL_PATH)
        return loaded_model.predict(self.data)