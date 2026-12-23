"""Simule une expérience RNA-seq (fiche 93) : 1000 gènes,
8 échantillons (4 témoins, 4 traités) séquencés en 2 lots,
profondeurs inégales. 100 gènes changent vraiment (verite.csv).
Écrit comptages.csv, echantillons_rnaseq.csv et verite.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(93)
G, n_de = 1000, 100
gene = [f"g{i:04d}" for i in range(1, G + 1)]
ech = pd.DataFrame({
    "echantillon": [f"E{j}" for j in range(1, 9)],
    "traite": [0, 0, 0, 0, 1, 1, 1, 1],
    "lot": ["A", "A", "B", "B", "A", "A", "B", "B"]})
# profondeur de séquençage inégale (facteur de taille vrai)
sf = np.exp(rng.normal(0, 0.35, 8))
# expression de base : très variable d'un gène à l'autre
mu0 = np.exp(rng.normal(4.0, 1.6, G))
# dispersion biologique : plus forte pour les gènes peu exprimés
alpha = (0.05 + 1.0 / mu0) * np.exp(rng.normal(0, 0.5, G))
# effet de lot propre à chaque gène
lot = rng.normal(0, 0.5, G)
# vrais effets du traitement : 100 gènes, |log2FC| de 0,5 à 2
lfc = np.zeros(G)
de = rng.choice(G, n_de, replace=False)
lfc[de] = rng.choice([-1, 1], n_de) * rng.uniform(0.5, 2.0, n_de)
eta = (np.log(mu0)[:, None] + np.log(sf)[None, :]
       + lot[:, None] * (ech["lot"] == "B").to_numpy()[None, :]
       + (lfc * np.log(2))[:, None] * ech["traite"].to_numpy()[None, :])
mu = np.exp(eta)
# binomiale négative (NB2) : variance = mu + alpha * mu^2
r = 1.0 / alpha[:, None]
k = rng.poisson(rng.gamma(r, mu / r))
pd.DataFrame(k, index=pd.Index(gene, name="gene"),
             columns=ech["echantillon"]).to_csv("comptages.csv")
ech.to_csv("echantillons_rnaseq.csv", index=False)
pd.DataFrame({"gene": gene, "log2fc_vrai": lfc.round(4),
              "alpha_vrai": alpha.round(4)}).to_csv("verite.csv",
                                                    index=False)
