"""Résume, pour la fiche, le passage du code imprimé avec le VRAI
modèle : scénario écrit (sortie_<patron>.txt, faux
serveur) contre vraies réponses rejouées (sortie_<patron>_reelle.txt,
REJOUER=reponses : vrais textes, vrais tokens comptés par Claude Code,
vraie durée d'appel à l'API), puis quelques faits tirés des réponses
enregistrées (reponses/). Écrit resume_reel.txt et,
pour la page de droite, vrai_<patron>.txt : le bilan réel de chaque patron."""
import json
import re
from pathlib import Path

ICI = Path(__file__).parent
PATRONS = {"chaine": "chaîne", "routage": "routage",
           "orchestrateur": "orchestr.", "relecteur": "relecteur"}
R = {int(f.name[:2]): json.loads(f.read_text("utf-8"))
     for f in sorted((ICI / "reponses").glob("[0-9]*.json"))}


def bilan(f):
    t = (ICI / f).read_text("utf-8")
    return re.search(r": (\d+) appels, (\d+) tokens, (\d+) s", t).groups()


lignes = [f"{'':10}{'appels':>12}{'tokens':>14}{'durée (s)':>14}",
          f"{'':10}{'écrit':>7}{'vrai':>5}{'écrit':>7}{'vrai':>7}"
          f"{'écrit':>8}{'vrai':>6}"]
for p, nom in PATRONS.items():
    a = bilan(f"sortie_{p}.txt")
    b = bilan(f"sortie_{p}_reelle.txt")
    ligne = [l for l in (ICI / f"sortie_{p}_reelle.txt").read_text(
        "utf-8").splitlines() if " appels, " in l][0]
    (ICI / f"vrai_{p}.txt").write_text(
        f"{ligne}\n", "utf-8")
    lignes.append(f"{nom:10}{a[0]:>7}{b[0]:>5}{a[1]:>7}{b[1]:>7}"
                  f"{a[2]:>8}{b[2]:>6}")
sans = [json.loads(f.read_text("utf-8")) for f in
        sorted((ICI / "reponses/sans_schema").glob("*.json"))]
fence = sum(r["reponse"].startswith("```json") for r in sans)
cout = sum(r["cout_usd"] for r in R.values())
lignes.append(f"{len(R)} appels, {cout:.2f} USD".replace(".", ",")
              + f" ; sans schéma : ```json {fence} fois sur {len(sans)}")
(ICI / "resume_reel.txt").write_text("\n".join(lignes) + "\n", "utf-8")
print("\n".join(lignes))
