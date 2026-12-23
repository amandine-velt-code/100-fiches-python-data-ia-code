import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (
    GridSearchCV, StratifiedKFold, cross_val_score,
    train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X_app, X_test, y_app, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y,
    random_state=39)

modele = make_pipeline(StandardScaler(),
                       LogisticRegression())
# Grille sur une échelle log : 0,001 ... 1000
grille = {"logisticregression__alpha":
          np.logspace(-3, 3, 7)}
plis = StratifiedKFold(5, shuffle=True,
                       random_state=39)   # 5 plis
rech = GridSearchCV(modele, grille, cv=plis,
                    scoring="balanced_accuracy")
rech.fit(X_app, y_app)       # 7 valeurs x 5 plis
meilleur = rech.best_params_
print("meilleur alpha :",
      meilleur["logisticregression__alpha"])
print(f"son score en VC : {rech.best_score_:.3f}")

# Estimation honnête : la recherche entière
# refaite dans chaque pli d'une VC externe
externe = StratifiedKFold(5, shuffle=True,
                          random_state=0)
imb = cross_val_score(rech, X_app, y_app,
                      cv=externe,
                      scoring="balanced_accuracy")
print(f"VC imbriquée : {imb.mean():.3f}"
      f" ± {imb.std():.3f}")

# Une seule fois, à la fin : le test
print(f"test : {rech.score(X_test, y_test):.3f}")
