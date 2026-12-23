import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

# Du pur hasard : 100 individus, 5 000 variables,
# une classe 0/1 tirée à pile ou face
rng = np.random.default_rng(38)
X = rng.normal(size=(100, 5000))
y = rng.integers(0, 2, 100)

# FAUX : choisir les 20 variables les plus liées
# à y (un test statistique par variable)
# sur TOUTES les données, puis valider
X20 = SelectKBest(k=20).fit_transform(X, y)
faux = cross_val_score(LogisticRegression(), X20, y)

# JUSTE : la sélection dans le pipeline, refaite
# sur l'apprentissage de chaque pli
modele = make_pipeline(SelectKBest(k=20),
                       LogisticRegression())
juste = cross_val_score(modele, X, y)

print(f"sélection avant : {faux.mean():.2f}")
print(f"dans le pipeline : {juste.mean():.2f}")
