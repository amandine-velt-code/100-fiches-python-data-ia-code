from sklearn.cluster import KMeans
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score,
                             silhouette_score)
from sklearn.preprocessing import StandardScaler

# 178 vins, 13 mesures chimiques ; les cépages
# (y) ne servent qu'à vérifier à la fin
X, y = load_wine(return_X_y=True)
Z = StandardScaler().fit_transform(X)  # même poids

# Réduction de dimension : 13 colonnes -> 2
acp = PCA(n_components=2).fit(Z)
part = acp.explained_variance_ratio_
print(f"variance gardée : {part.round(2)}"
      f" = {part.sum():.2f}")

# Combien de groupes ? silhouette pour k = 2 à 6
# n_init=10 : 10 départs, on garde le meilleur
for k in range(2, 7):
    km = KMeans(k, n_init=10,
                random_state=0).fit(Z)
    s = silhouette_score(Z, km.labels_)
    print(f"k = {k} : silhouette {s:.3f}")

# Les groupes retrouvent-ils les 3 cépages ?
km = KMeans(3, n_init=10, random_state=0).fit(Z)
ari = adjusted_rand_score(y, km.labels_)
print(f"accord avec les cépages (ARI) : {ari:.2f}")
