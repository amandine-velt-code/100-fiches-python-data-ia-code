import re
import anthropic
from pydantic import BaseModel
from recherche import P, Q, REPR, classer, lire
R = lire("reponses.jsonl")  # même ordre que Q
rangs = classer(REPR["car."])  # on en fournit 3
# 1. Contrôles automatiques, sans LLM
for q, r, rang in zip(Q, R, rangs, strict=True):
    rep, att = r["reponse"], q["attendus"]
    cites = set(re.findall(r"\[([\w-]+)\]", rep))
    vu = set(att) & set(rang[:3])  # fournis
    ok = {"refus": ("sais pas" in rep) != bool(vu)}
    if vu:
        ok["exactitude"] = q["valeur"] in rep
        ok["citation"] = (cites & vu and
                          cites <= set(rang[:3]))
    if not all(ok.values()):
        print(q["id"], "échec :",
              *[c for c, v in ok.items() if not v])
# 2. LLM juge de fidélité, au format imposé
class Verdict(BaseModel):
    hors_extraits: list[str]  # 1. non soutenu
    fidele: bool              # 2. puis verdict
CONSIGNE = ("Fidèle = toute affirmation est dans"
            " les extraits. Ignore ce que tu sais.")
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY
accord = []
for q, r, rang in zip(Q, R, rangs, strict=True):
    if r["humain"] is None:  # refus : non jugé
        continue
    ext = "".join(f"\n[{i}] {P[i]}"
                  for i in rang[:3])
    v = client.messages.parse(
        model="claude-opus-5-6", max_tokens=2000,
        system=CONSIGNE, output_format=Verdict,
        messages=[{"role": "user", "content":
            f"Question : {q['question']}{ext}"
            f"\nRéponse : {r['reponse']}"}],
    ).parsed_output  # None si le modèle refuse
    accord.append(v.fidele == r["humain"])
    if not accord[-1]:  # désaccord avec l'humain
        print(q["id"], "juge :", v.fidele)
print("accord", sum(accord), "sur", len(accord))
