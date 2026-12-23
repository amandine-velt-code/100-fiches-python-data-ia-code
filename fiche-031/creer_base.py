import sqlite3
import pandas as pd

# Les deux CSV deviennent deux tables
rel = pd.read_csv("releves.csv", sep=";",
                  decimal=",")
par = pd.read_csv("parcelles.csv", sep=";")

con = sqlite3.connect("essai.db")  # crée la base
# replace : écrase la table si on relance
rel.to_sql("releves", con, index=False,
           if_exists="replace")
par.to_sql("parcelles", con, index=False,
           if_exists="replace")
con.close()
