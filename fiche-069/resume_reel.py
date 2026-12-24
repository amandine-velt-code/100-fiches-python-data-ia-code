"""Résume les vraies réponses enregistrées par appeler_claude.sh, dans
la présentation d'appel.py (non imprimé ; écrit sortie_reelle.txt).
Coût : celui qu'affiche claude -p (tarif de Claude Opus 5.6)."""
import json
import textwrap
from pathlib import Path

R = [json.loads(f.read_text("utf-8"))
     for f in sorted(Path("reponses").glob("appel1_*.json"))]
print(textwrap.fill(R[0]["reponse"], 50))
print(" " * 17 + "appel 1  appel 2")
for nom, cle in (("entrée", "input_tokens"),
                 ("mise en cache", "cache_creation_input_tokens"),
                 ("relue en cache", "cache_read_input_tokens"),
                 ("sortie", "output_tokens")):
    print(f"{nom:>14} : " + "  ".join(
        f"{r['jetons'][cle]:7}" for r in R) + " tokens")
print(f"{'coût affiché':>14} : " + "  ".join(
    f"{r['cout_usd']:.5f}" for r in R) + " $")
