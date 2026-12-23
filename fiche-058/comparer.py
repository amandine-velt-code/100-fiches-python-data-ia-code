from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    RandomForestClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (
    StratifiedKFold, cross_val_score)
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
plis = StratifiedKFold(5, shuffle=True,
                       random_state=42)

# Distances et pénalités : mettre à l'échelle
def ech(modele):
    return make_pipeline(StandardScaler(), modele)

modeles = {
    "référence": DummyClassifier(),  # majorité
    "logistique": ech(LogisticRegression()),
    "k voisins": ech(KNeighborsClassifier(15)),
    "SVM (RBF)": ech(SVC()),
    "naïf bayésien": GaussianNB(),
    "arbre": DecisionTreeClassifier(
        max_depth=4, random_state=0),
    "forêt": RandomForestClassifier(
        random_state=0),
    "boosting": HistGradientBoostingClassifier(
        random_state=0),
}
for nom, m in modeles.items():
    s = cross_val_score(m, X, y, cv=plis,
                        scoring="balanced_accuracy")
    print(f"{nom:<14}{s.mean():.3f}"
          f" ± {s.std():.3f}")
