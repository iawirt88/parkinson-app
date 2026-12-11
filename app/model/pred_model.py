import joblib
from pathlib import Path
import pandas as pd
MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"

class Prediction:
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.loaded_model = joblib.load(MODEL_PATH)

    def model_pred(self):
        return self.loaded_model.predict(self.data)