import pandas as pd
import joblib
from xgboost import XGBClassifier
RANDOM_STATE = 42

class Model:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def spliting_data(self):
        self.X = self.df.drop(columns=['Diagnosis']).values
        self.y = self.df['Diagnosis'].values

    def learning_model(self):
        self.model = XGBClassifier(RANDOM_STATE, max_depth=1)

        self.model.fit(self.X, self.y)

        joblib.dump(self.model, "model.joblib")

    def model_pred(self, X_for_pred: pd.DataFrame):
        loaded_model = joblib.load("model.joblib")
        return loaded_model.predict(X_for_pred)



    