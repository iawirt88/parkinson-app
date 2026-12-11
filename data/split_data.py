from sklearn.model_selection import train_test_split
import pandas as pd

df = pd.read_csv("data/parkinsons_disease_data.csv")

train_df, test_df = train_test_split(
    df.values,
    test_size=0.2,
    stratify=df['Diagnosis'],
    random_state=42,
    shuffle=True
)
train_df = pd.DataFrame(train_df, columns=df.columns)
test_df = pd.DataFrame(test_df, columns=df.columns)

test_df = test_df.drop(columns='Diagnosis')

train_df.to_csv("data/parkinsons_disease_train_data.csv", index=False, encoding="utf-8-sig")
test_df.to_csv("data/parkinsons_disease_test_data.csv", index=False, encoding="utf-8-sig")