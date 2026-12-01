import pandas as pd
from sklearn.model_selection import train_test_split, cross_validate
from xgboost import XGBClassifier
RANDOM_STATE = 42

class Model:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def spliting_data(self):
        self.X = self.df.drop(columns=['Diagnosis']).values
        self.y = self.df['Diagnosis'].values

    def learning_model(self):
        X_train, X_test, y_train, y_test = train_test_split(
            self.X,
            self.y,
            train_size=0.2,
            shuffle=True,
            stratify=self.y,
            random_state=RANDOM_STATE
        )

        self.model = XGBClassifier(RANDOM_STATE, max_depth=1)

        self.model.fit(X_train, y_train)

    def model_pred(self, X_for_pred: pd.DataFrame):
        self.model.predict(X_for_pred)



    