"""Compare les requêtes reçues par le faux serveur pour les deux
agents (SDK seul, Pydantic AI) et compte leurs lignes de code."""
import json
import sys
from pathlib import Path

ICI = Path(__file__).parent


def lire(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8")]


def lignes(*fichiers):  # lignes non vides
    return sum(1 for f in fichiers
               for l in (ICI / f).read_text().splitlines()
               if l.strip())


sdk, pai = lire(sys.argv[1]), lire(sys.argv[2])
print(f"{'':28}{'SDK seul':>10}{'Pydantic AI':>13}")
print(f"{'lignes de code non vides':28}"
      f"{lignes('sdk/agent.py', 'sdk/outils_labo.py'):>10}"
      f"{lignes('agent_pai.py', 'outils_pai.py'):>13}")
for i, (a, b) in enumerate(zip(sdk, pai), 1):
    print(f"{f'octets, requête {i}':28}"
          f"{a['octets']:>10}{b['octets']:>13}")
print(f"{'octets, total':28}"
      f"{sum(x['octets'] for x in sdk):>10}"
      f"{sum(x['octets'] for x in pai):>13}")
print(f"{'messages dans la requête 4':28}"
      f"{len(sdk[-1]['corps']['messages']):>10}"
      f"{len(pai[-1]['corps']['messages']):>13}")
c1, c2 = sdk[0]["corps"], pai[0]["corps"]
print("champs du SDK seul :",
      ", ".join(sorted(set(c1) - set(c2))))
ajout = sorted(set(c2) - set(c1))
assert ajout == ["output_config", "stream", "tool_choice"]
print("champs de Pydantic AI seul :", ajout[0] + ",")
print(f"    stream ({c2['stream']}),",
      f"tool_choice ({c2['tool_choice']['type']})")
fmt = c2["output_config"]["format"]
assert set(fmt["schema"]["properties"]) == {
    "equipe", "taux", "trop_eleve"}
print(f"output_config : {fmt['type']}, schéma de Verdict")
