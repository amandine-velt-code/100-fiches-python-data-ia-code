"""Entraînement de la fiche 61 (non imprimé) : le pipeline de la fiche 53
(mise à l'échelle + encodage + régression logistique) sur
vigne_2025.csv, 25 % gardés pour le test. Importé par sauver.py."""
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DONNEES = "vigne_2025.csv"
d = pd.read_csv(DONNEES)
X, y = d.drop(columns="malade"), d["malade"]
X_app, X_test, y_app, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=0)
modele = make_pipeline(
    make_column_transformer(
        (StandardScaler(), ["humidite", "temp"]),
        (OneHotEncoder(handle_unknown="ignore"), ["cepage"])),
    LogisticRegression())
modele.fit(X_app, y_app)
auc = roc_auc_score(y_test, modele.predict_proba(X_test)[:, 1])
