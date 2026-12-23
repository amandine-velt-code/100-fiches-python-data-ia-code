import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (OneHotEncoder,
                                   StandardScaler)

df = pd.read_csv("vigne.csv")
X = df.drop(columns="malade")       # les mesures
y = df["malade"]                    # à prédire
X_app, X_test, y_app, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y,
    random_state=37)

# Paires (préparation, colonnes), une par type
prepa = make_column_transformer(
    (make_pipeline(SimpleImputer(strategy="median"),
                   StandardScaler()),
     ["humidite", "temp"]),          # nombres
    (OneHotEncoder(handle_unknown="ignore"),
     ["cepage", "sol"]),             # catégories
)
modele = make_pipeline(prepa, LogisticRegression())

modele.fit(X_app, y_app)   # apprend tout le bloc
print("colonnes créées :",
      len(modele[:-1].get_feature_names_out()))
print("exactitude test :",
      round(modele.score(X_test, y_test), 3))
proba = modele.predict_proba(X_test.head(3))[:, 1]
print("P(malade), 3 plants :", proba.round(2))

# Paramètre d'une étape : <étape>__<paramètre>
# (alpha : force de la régularisation)
p = modele.get_params()
print("alpha :", p["logisticregression__alpha"])

joblib.dump(modele, "modele.joblib")  # sauvegarder
m2 = joblib.load("modele.joblib")     # recharger
identique = (m2.predict(X_test)
             == modele.predict(X_test)).all()
print("même résultat :", identique)
