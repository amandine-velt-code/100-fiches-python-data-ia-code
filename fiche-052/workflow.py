from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import (
    cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Données : X = les mesures (une ligne par
# tumeur), y = le diagnostic à prédire.
# Vos données : X = df.drop(columns="diag"),
#               y = df["diag"]
X, y = load_breast_cancer(return_X_y=True,
                          as_frame=True)

# Séparer le test AVANT tout le reste
X_app, X_test, y_app, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y,
    random_state=36)   # même découpe à chaque fois

# Référence : prédit toujours la classe
# la plus fréquente
ref = DummyClassifier(strategy="most_frequent")

# Pipeline : préparation et modèle, en un bloc
modele = make_pipeline(StandardScaler(),
                       LogisticRegression())

# Validation croisée, sur l'apprentissage seul
for nom, m in [("référence", ref),
               ("modèle", modele)]:
    sc = cross_val_score(
        m, X_app, y_app, cv=5,         # 5 plis
        scoring="balanced_accuracy")
    print(f"{nom} : {sc.mean():.3f}",
          f"± {sc.std():.3f}")  # ± écart-type

# Test : entraîner, puis noter UNE seule fois
modele.fit(X_app, y_app)
pred = modele.predict(X_test)
score = balanced_accuracy_score(y_test, pred)
print(f"test (114 tumeurs) : {score:.3f}")
