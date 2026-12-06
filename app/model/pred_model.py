import joblib

class Prediction:
    def __init__(self, data):
        self.data = data

    def model_pred(self):
        loaded_model = joblib.load("model.joblib")
        return loaded_model.predict(self.data)