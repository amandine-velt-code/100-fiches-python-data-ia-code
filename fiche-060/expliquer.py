import pandas as pd
import shap
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import (
    partial_dependence, permutation_importance)
from sklearn.model_selection import train_test_split

d = pd.read_csv("parcelles_ble.csv")
X = d.drop(columns="rendement")
X_app, X_test, y_app, y_test = train_test_split(
    X, d["rendement"], test_size=0.25,
    random_state=0)
foret = RandomForestRegressor(random_state=0)
foret.fit(X_app, y_app)
r2 = foret.score(X_test, y_test)
print(f"R² test : {r2:.2f}")
imp = pd.DataFrame(index=X.columns)
# 2. Impureté : calculée sur l'apprentissage
imp["impureté"] = foret.feature_importances_
# 3. Permutation : baisse du R² sur le test
p = permutation_importance(foret, X_test,
    y_test, n_repeats=10, random_state=0)
imp["permut."] = p.importances_mean
imp["é.-t."] = p.importances_std
# 5. SHAP : |contribution| moyenne, en t/ha
e = shap.TreeExplainer(foret)(X_test)
imp["|SHAP|"] = abs(e.values).mean(axis=0)
print(imp.sort_values("permut.",
                      ascending=False).round(3))

# Additivité : base + somme = prédiction
pred = foret.predict(X_test)
ecart = e.base_values + e.values.sum(1) - pred
print(f"Écart maximal : {abs(ecart).max():.0e}")
k = 0  # 1re ligne du test : parcelle 662
print(f"Base {e.base_values[k]:.2f}, prédiction",
      f"{pred[k]:.2f} t/ha, contributions :")
print(pd.DataFrame({"valeur": X_test.iloc[k],
                    "SHAP": e.values[k].round(2)}))

# Dépendance partielle : effet moyen de la pluie
g = [100, 175, 250, 325, 400]
dp = partial_dependence(
    foret, X_test, ["pluie"], method="brute",
    custom_values={"pluie": g})
print("Pluie (mm) :", g)
print("Rendement :", dp["average"][0].round(2))
