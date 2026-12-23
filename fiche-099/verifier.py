# verifier.py : contrôle du codage de Claude
import json
import pandas as pd
from sklearn.metrics import cohen_kappa_score

seg = pd.read_json("entretiens.jsonl", lines=True)
txt = dict(zip(seg.id, seg.texte))
t = pd.read_csv("codage_humain.csv",
                index_col="id")  # référence
t.columns = ["humain"]
ex = {}
for p in ["p1", "p2"]:  # 2 passes de 12 réponses
    s = []
    for e in sorted(seg.entretien.unique()):
        f = f"reponses/{p}_{e}.json"
        with open(f, encoding="utf-8") as fh:
            r = json.load(fh)["reponse"]
        s += r["segments"]
    d = pd.DataFrame(s).set_index("id")
    assert sorted(d.index) == sorted(t.index)
    t[p], ex[p] = d.code, d.extrait
    ok = [d.extrait[i] in txt[i] for i in d.index]
    print(f"{p} : citations exactes {sum(ok)}/72")

for a, b in [("humain", "p1"), ("humain", "p2"),
             ("p1", "p2")]:
    acc = (t[a] == t[b]).mean()
    k = cohen_kappa_score(t[a], t[b])
    print(f"{a}/{b} : accord {acc:.3f},",
          f"kappa {k:.3f}")
print("extraits identiques p1/p2 :",
      (ex["p1"] == ex["p2"]).sum())
print("DOUTE :", (t == "DOUTE").sum().to_dict())
print(t[t.humain != t.p1].rename_axis(None))
t.to_csv("codes.csv")  # pour R
