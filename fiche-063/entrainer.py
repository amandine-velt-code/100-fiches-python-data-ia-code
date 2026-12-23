import torch
from torch import nn
from torch.utils.data import (DataLoader,
                              TensorDataset)
from sklearn.datasets import make_moons

torch.manual_seed(45)            # graine des poids
# Les données de la fiche 62 ; a : apprentissage,
# v : validation
X, y = make_moons(400, noise=0.2, random_state=44)
X = torch.tensor(X, dtype=torch.float32)
y = torch.tensor(y, dtype=torch.float32)
Xa, ya, Xv, yv = X[:300], y[:300], X[300:], y[300:]
# Lots de 32 exemples, mélangés à chaque époque
lots = DataLoader(TensorDataset(Xa, ya),
                  batch_size=32, shuffle=True)

modele = nn.Sequential(          # 2 -> 16 -> 1
    nn.Linear(2, 16), nn.ReLU(),
    nn.Linear(16, 1))            # sortie : logit
perte_fn = nn.BCEWithLogitsLoss()  # + sigmoïde
opt = torch.optim.AdamW(modele.parameters(),
                        lr=0.01)

for epoque in range(1, 101):
    modele.train()               # apprentissage
    for xb, yb in lots:          # lots de 32
        logit = modele(xb).squeeze(1)  # sortie
        perte = perte_fn(logit, yb)
        opt.zero_grad()          # remet à zéro
        perte.backward()         # gradients
        opt.step()               # un pas
    if epoque in (1, 10, 50, 100):
        modele.eval()            # évaluation
        with torch.no_grad():    # sans gradient
            lv = modele(Xv).squeeze(1)
            pv = perte_fn(lv, yv).item()
            ok = (lv > 0) == yv.bool()
        print(f"époque {epoque:3d}  perte val. "
              f"{pv:.3f}  exactitude "
              f"{ok.float().mean():.2f}")

torch.save(modele.state_dict(), "modele.pt")
