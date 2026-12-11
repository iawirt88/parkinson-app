import joblib
import pandas as pd

class Prediction:
    def __init__(self, data: pd.DataFrame):
        self.data = data

    def model_pred(self):
        loaded_model = joblib.load("../app/model/model.joblib")
        return loaded_model.predict(self.data)