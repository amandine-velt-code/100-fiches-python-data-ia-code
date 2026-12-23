import pandas as pd

# Export d'Excel en français : « ; » et virgule
df = pd.read_csv("releves.csv", sep=";",
                 decimal=",", parse_dates=["date"])
print(df.shape)
print(df.head(3))
print(df.dtypes)
