import sqlite3
import pandas as pd

con = sqlite3.connect("essai.db")

# Chaque requête du fichier, séparée par « ; »
with open("requetes.sql", encoding="utf-8") as f:
    texte = f.read()
for sql in texte.split(";"):
    if sql.strip():
        print(pd.read_sql_query(sql, con), "\n")

# Une valeur venue de l'extérieur : paramètre ?
sql = "SELECT plante FROM releves WHERE variete = ?"
# params : un tuple, d'où la virgule finale
r = pd.read_sql_query(sql, con, params=("Apache",))
print(r["plante"].tolist())
con.close()
