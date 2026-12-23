"""Simule le parc de machines de la fiche 97 (maintenance prédictive).
24 machines (14 pompes, 10 moteurs), un relevé par poste de 8 h
(0 h, 8 h, 16 h) en 2026 : vibration (mm/s), température (°C),
pression (bar). Chaque machine a ses propres niveaux de base, et sa
charge de production varie d'un jour à l'autre (elle déplace les
trois mesures, comme une dégradation). Pannes rares ; 80 % sont
précédées d'une dégradation progressive (4 à 15 jours), les autres
arrivent sans signe. Après une panne, la machine est arrêtée le
reste du jour et le lendemain (réparation), puis repart à neuf.
Capteur de vibration muet quelques jours sur trois machines ; celui
de pression de M05 dérive à partir du 15 octobre (−0,4 % par jour),
sans panne.
Écrit capteurs.csv.gz, pannes.csv (journal chronologique) et
verite.csv (la panne avait-elle un signe avant-coureur ?)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(97)
jours = pd.date_range("2026-01-01", "2026-12-31", freq="D")
nj = len(jours)
derive = pd.Timestamp("2026-10-15")
lignes, pannes = [], []
for i in range(1, 25):
    nom = f"M{i:02d}"
    pompe = i <= 14
    vib0 = (2.5 if pompe else 4.0) * np.exp(rng.normal(0, 0.2))
    temp0 = (55 if pompe else 70) + rng.normal(0, 4)
    pres0 = (6.0 if pompe else 3.0) + rng.normal(0, 0.4)
    # charge de production : AR(1) journalier autour de 0
    ch = np.zeros(nj)
    for k in range(1, nj):
        ch[k] = 0.8 * ch[k - 1] + rng.normal(0, 0.06)
    # dates de panne : processus de Poisson, 2 à 5 par an
    taux = rng.uniform(2.0, 5.0) / 365
    jp, t = [], 15 + rng.exponential(1 / taux)
    while t < nj - 1:
        jp.append(int(t))
        t += 10 + rng.exponential(1 / taux)
    # dégradation u (0 = neuf, 1 = juste avant la panne)
    u = np.zeros((nj, 3))          # 3 relevés par jour
    arret = np.zeros((nj, 3), bool)
    for k in jp:
        heure = rng.integers(1, 3)  # panne après le relevé
        arret[k, heure:] = True
        if k + 1 < nj:
            arret[k + 1, :] = True
        signe = rng.random() < 0.8  # signe avant-coureur
        pannes.append((nom, jours[k].date().isoformat(), int(signe)))
        if signe:
            L = rng.uniform(4, 15)
            amp = rng.uniform(0.4, 1.2)
            for dj in range(int(L) + 1):
                if k - dj >= 0:
                    x = np.clip((L - dj - np.array([2, 1, 0]) / 3)
                                / L, 0, 1)
                    u[k - dj] = np.maximum(u[k - dj], amp * x ** 2)
    muet = np.zeros(nj, bool)
    if nom in ("M03", "M11", "M16"):
        d0 = rng.integers(40, 300)
        muet[d0:d0 + rng.integers(3, 11)] = True
    for jj in range(nj):
        for h in range(3):
            if arret[jj, h]:
                continue
            x, q = u[jj, h], ch[jj]
            vib = (vib0 * (1 + 0.9 * x) * np.exp(q)
                   * np.exp(rng.normal(0, 0.15)))
            temp = temp0 + 5 * x + 20 * q + rng.normal(0, 1.5)
            pres = (pres0 * (1 - 0.08 * x) * (1 + 0.5 * q)
                    + rng.normal(0, 0.12))
            if nom == "M05" and jours[jj] >= derive:
                pres *= 1 - 0.004 * (jours[jj] - derive).days
            lignes.append((nom, jours[jj] + pd.Timedelta(hours=8 * h),
                           np.nan if muet[jj] else round(vib, 2),
                           round(temp, 1), round(pres, 2)))
c = pd.DataFrame(lignes, columns=["machine", "instant", "vib", "temp",
                                  "pres"])
c.to_csv("capteurs.csv.gz", index=False,
         compression={"method": "gzip", "mtime": 0})
# journal chronologique, comme en usine
j = pd.DataFrame(pannes, columns=["machine", "date", "signe"])
j = j.sort_values(["date", "machine"])
j[["machine", "date"]].to_csv("pannes.csv", index=False)
j.to_csv("verite.csv", index=False)  # signe : connu car simulé
