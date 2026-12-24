import pandas as pd
import shap
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import (
    partial_dependence, permutation_importance)
from sklearn.model_selection import train_test_split

donnees = pd.read_csv("parcelles_ble.csv")
X = donnees.drop(columns="rendement")
X_app, X_test, y_app, y_test = train_test_split(
    X, donnees["rendement"], test_size=0.25,
    random_state=0)
foret = RandomForestRegressor(random_state=0)
foret.fit(X_app, y_app)
r2 = foret.score(X_test, y_test)
print(f"R² test : {r2:.2f}")

# § 2. Impureté : calculée sur l'apprentissage
imp = pd.DataFrame(index=X.columns)
imp["impureté"] = foret.feature_importances_

# § 3. Permutation : baisse du R² sur le test
perm = permutation_importance(
    foret, X_test, y_test, n_repeats=10,
    random_state=0)
imp["permut."] = perm.importances_mean
imp["é.-t."] = perm.importances_std

# § 5. SHAP : |contribution| moyenne, en t/ha
expl = shap.TreeExplainer(foret)(X_test)
imp["|SHAP|"] = abs(expl.values).mean(axis=0)
print(imp.sort_values("permut.",
                      ascending=False).round(3))

# § 5. Une parcelle : base + contributions
pred = foret.predict(X_test)
ecart = expl.base_values + expl.values.sum(1) - pred
print(f"\nÉcart maximal : {abs(ecart).max():.0e}")
rang = 0  # 1re ligne du test : parcelle 662
base = expl.base_values[rang]
print(f"Base {base:.2f}, prédiction",
      f"{pred[rang]:.2f} t/ha, contributions :")
print(pd.DataFrame({
    "valeur": X_test.iloc[rang],
    "SHAP": expl.values[rang].round(2)}))

# § 4. Dépendance partielle de la pluie
grille = [100, 175, 250, 325, 400]
pdp = partial_dependence(
    foret, X_test, ["pluie"], method="brute",
    custom_values={"pluie": grille})
print("\nPluie (mm) :", grille)
print("Rendement :", pdp["average"][0].round(2))
