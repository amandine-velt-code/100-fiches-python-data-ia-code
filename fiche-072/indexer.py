from datetime import date
from pathlib import Path
import duckdb
import pandas as pd
from sklearn.feature_extraction import text
from decouper import titres

DOCS = {"protocole_v1.md": "2023-03-01",
        "protocole_v2.md": "2026-03-02"}
df = pd.DataFrame(  # morceaux et métadonnées
    [{"source": f, "date": date.fromisoformat(d),
      "texte": m} for f, d in DOCS.items()
     for m in titres(Path(f).read_text("utf-8"))])
v = text.TfidfVectorizer().fit(df["texte"])
X = v.transform(df["texte"]).toarray()  # unitaires
df["vecteur"] = list(X.astype("float32"))
df.to_parquet("index.parquet")  # la « base »

q = v.transform(["à quelle vitesse centrifuger"])
SQL = """SELECT source, date,
  list_cosine_similarity(vecteur, $q::FLOAT[]) c,
  regexp_extract(texte, 'centrifuger ([^.]*)', 1)
  FROM 'index.parquet' {} ORDER BY c DESC
  LIMIT {}"""
p = {"q": q.toarray()[0].tolist()}
FILTRES = {"": 2, "WHERE date >= '2025-01-01'": 1}
for f, k in FILTRES.items():  # k : LIMIT
    print(f or "sans filtre", ":")
    for src, d, c, fait in duckdb.sql(
            SQL.format(f, k), params=p).fetchall():
        print(f"  {src} {d} {c:.3f} {fait}")
