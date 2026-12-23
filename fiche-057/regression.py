import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (mean_absolute_error,
    r2_score, root_mean_squared_error)
from sklearn.model_selection import (
    cross_validate, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    PolynomialFeatures, StandardScaler)

# 30 parcelles simulées : le rendement (t/ha)
# culmine vers 20 °C, avec du bruit
rng = np.random.default_rng(41)
temp = rng.uniform(12, 28, 30)
rend = 9 - 0.06 * (temp - 20) ** 2
rend = rend + rng.normal(0, 0.6, 30)
X = temp.reshape(-1, 1)      # 1 colonne
X_app, X_test, y_app, y_test = train_test_split(
    X, rend, test_size=0.25, random_state=41)

def courbe(degre):
    # Polynôme du degré choisi, sans
    # régularisation
    return make_pipeline(
        PolynomialFeatures(degre), StandardScaler(),
        LinearRegression())

for d in (1, 2, 15):
    cv = cross_validate(
        courbe(d), X_app, y_app, cv=5,
        scoring="neg_root_mean_squared_error",
        return_train_score=True)
    app = -cv["train_score"].mean()  # signe -
    val = -cv["test_score"].mean()
    print(f"degré {d:2} : RMSE app {app:.2f}"
          f" | validation {val:.2f}")

# Le degré 2 retenu, comparé à la moyenne
for nom, m in [("moyenne", DummyRegressor()),
               ("degré 2", courbe(2))]:
    p = m.fit(X_app, y_app).predict(X_test)
    mae = mean_absolute_error(y_test, p)
    rmse = root_mean_squared_error(y_test, p)
    r2 = r2_score(y_test, p)
    print(f"{nom} : MAE {mae:.2f} "
          f"RMSE {rmse:.2f} R² {r2:.2f}")
