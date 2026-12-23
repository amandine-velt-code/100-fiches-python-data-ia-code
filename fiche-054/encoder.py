import pandas as pd
from sklearn.preprocessing import (OneHotEncoder,
                                   OrdinalEncoder)

df = pd.DataFrame({
    "cepage": ["merlot", "syrah", "pinot", "syrah"],
    "vigueur": ["faible", "forte",
                "moyenne", "faible"],
})
# Catégories sans ordre : une colonne 0/1 chacune
# sparse_output=False : un tableau lisible
oh = OneHotEncoder(sparse_output=False)
print(oh.fit_transform(df[["cepage"]]))
print(oh.get_feature_names_out())

# Catégories ordonnées : on donne l'ordre soi-même
od = OrdinalEncoder(
    categories=[["faible", "moyenne", "forte"]])
print(od.fit_transform(df[["vigueur"]]).ravel())
# .ravel() : aplatit le résultat en une ligne
