from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, classification_report,
    confusion_matrix, fbeta_score, make_scorer,
    roc_auc_score)
from sklearn.model_selection import (
    TunedThresholdClassifierCV, train_test_split)

# 2 000 plantes simulées, 1 sur 10 malade
# (classe 1 = positive, celle qu'on cherche)
X, y = make_classification(
    n_samples=2000, n_features=8, n_informative=4,
    weights=[0.9], random_state=40)
X_app, X_test, y_app, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y,
    random_state=40)

modele = LogisticRegression().fit(X_app, y_app)
pred = modele.predict(X_test)     # seuil 0,5
# Lignes : vraie classe ; colonnes : prédite
print(confusion_matrix(y_test, pred))
print(classification_report(
    y_test, pred, target_names=["saine", "malade"]))

# Scores qui ne dépendent d'aucun seuil
# Colonne 1 = probabilité de la classe 1
proba = modele.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, proba)
print(f"AUC ROC : {auc:.3f}")
ap = average_precision_score(y_test, proba)
print(f"AP (aire PR) : {ap:.3f}")
print(f"hasard en PR : {y_test.mean():.3f}")

# Seuil choisi par validation croisée,
# sur le jeu d'apprentissage seul.
# F2 privilégie le rappel (beta = 2)
f2 = make_scorer(fbeta_score, beta=2)
regle = TunedThresholdClassifierCV(
    LogisticRegression(), scoring=f2).fit(
    X_app, y_app)
print(f"seuil : {regle.best_threshold_:.2f}")
print(confusion_matrix(y_test,
                       regle.predict(X_test)))
