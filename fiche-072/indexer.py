from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
from sklearn.feature_extraction import text

from decouper import titres

# 1. Les morceaux et leurs métadonnées
DOCS = {"protocole_v1.md": "2023-03-01",
        "protocole_v2.md": "2026-03-02"}
df = pd.DataFrame(
    [{"source": f, "date": date.fromisoformat(jour),
      "texte": m} for f, jour in DOCS.items()
     for m in titres(Path(f).read_text("utf-8"))])

# 2. Un vecteur par morceau (unitaire), en Parquet
tfidf = text.TfidfVectorizer().fit(df["texte"])
vecteurs = tfidf.transform(df["texte"]).toarray()
df["vecteur"] = list(vecteurs.astype("float32"))
df.to_parquet("index.parquet")  # la « base »

# 3. Chercher, avec ou sans filtre sur la date
question = tfidf.transform(
    ["à quelle vitesse centrifuger"]).toarray()[0]
SQL = """SELECT source, date,
  list_cosine_similarity(vecteur, $q::FLOAT[]) c,
  regexp_extract(texte, 'centrifuger ([^.]*)', 1)
  FROM 'index.parquet' {} ORDER BY c DESC
  LIMIT {}"""
params = {"q": question.tolist()}
FILTRES = {"": 2, "WHERE date >= '2025-01-01'": 1}

for filtre, limite in FILTRES.items():
    print(filtre or "sans filtre", ":")
    requete = SQL.format(filtre, limite)
    res = duckdb.sql(requete, params=params)
    for src, jour, cos, fait in res.fetchall():
        print(f"  {src} {jour} {cos:.3f} {fait}")
