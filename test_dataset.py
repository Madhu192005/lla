import pandas as pd

df = pd.read_csv("data/logs.csv")

print(df.head())
print("\nClass Distribution:")
print(df["severity"].value_counts())