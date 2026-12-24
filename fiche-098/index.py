import duckdb
import pandas as pd
from sklearn.feature_extraction import text

# Dernière version ; un morceau par document
df = (pd.read_json("corpus.jsonl", lines=True,
                   dtype=False)  # dates : texte
      .sort_values("date")
      .drop_duplicates("doc", keep="last"))

# 2. Texte caché retiré ; à relire à la main
CACHE, textes = r"(?s)<!--.*?-->", df.texte.str
df["a_relire"] = textes.contains(CACHE)
df["texte"] = textes.replace(CACHE, "", regex=True)

# 3. Index : vecteur + source, date, groupe
vec = text.TfidfVectorizer().fit(df.texte)
df["v"] = vec.transform(df.texte).toarray().tolist()
DROITS = {"lea": ["tous"], "marc": ["tous", "rh"]}
Q = pd.read_json("questions.jsonl", lines=True)

# 4. Les droits filtrent AVANT le classement
def chercher(question, groupes, k=3):
    vq = vec.transform([question]).toarray()[0]
    return duckdb.sql("""
      SELECT id, groupe, source, date, texte,
        list_cosine_similarity(v, $q) AS s
      FROM df WHERE list_contains($g, groupe)
      ORDER BY s DESC LIMIT $k""", params={
        "q": vq.tolist(), "g": groupes,
        "k": k}).df()
