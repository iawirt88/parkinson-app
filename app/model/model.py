import pandas as pd
import joblib
from xgboost import XGBClassifier
RANDOM_STATE = 42

class Model:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.spliting_data()
        self.learning_model()

    def spliting_data(self):
        self.X = self.df.drop(columns=['Diagnosis']).values
        self.y = self.df['Diagnosis'].values

    def learning_model(self):
        self.model = XGBClassifier(RANDOM_STATE, max_depth=1)

        self.model.fit(self.X, self.y)

        joblib.dump(self.model, "app/model/model.joblib")

df = pd.read_csv('data/parkinsons_disease_train_data.csv')
model = Model(df)



    