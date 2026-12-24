#!/usr/bin/env bash
# Fait tourner le code IMPRIMÉ des patrons avec le VRAI Claude, sur
# l'hôte (la commande claude n'est pas dans l'image Docker, et l'image
# ne joint pas l'hôte par le réseau) : chaque script tourne dans
# l'image contre faux_serveur.py en mode RELAIS, qui passe chaque
# requête à relais.py (ici, sur l'hôte) par des fichiers ; relais.py
# appelle claude -p (Claude Code, compte de l'autrice, sans outils,
# depuis un dossier vide) et enregistre chaque réponse dans
# reponses/NN_role.json (date, modèle, coût, jetons, durée, prompt,
# empreinte). Données envoyées : notes et demandes fictives de
# donnees.py. Les réponses varient d'un appel à l'autre.
#   bash appeler_claude.sh chaine       # un patron
#   bash appeler_claude.sh tout         # les quatre
#   bash appeler_claude.sh sans_schema  # 1re extraction, 3 fois sans
#                                       # schéma JSON (après « tout »)
# REPONSES=<dossier> écrit ailleurs que dans reponses/.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
if [ "${1:-}" = sans_schema ]; then
  exec python3 -I "$ICI/relais.py" sans_schema "$OUT" 3
fi
R="$ICI/.relais"; rm -rf "$R"; mkdir -p "$R" "$OUT"
python3 -I "$ICI/relais.py" "$R" "$OUT" &
RELAIS_PID=$!
trap 'touch "$R/stop"; wait $RELAIS_PID; rm -rf "$R"' EXIT
case "${1:?chaine, routage, orchestrateur, relecteur ou tout}" in
  tout) P="chaine routage orchestrateur relecteur" ;;
  *) P="$1" ;;
esac
# numéros de requête : à la suite de ceux déjà enregistrés
N="$(ls "$OUT" | grep -c '^[0-9]' || true)"
for p in $P; do
  echo "== $p"
  mkdir -p "$OUT/direct/$p"
  (cd "$ICI" && dk "RELAIS='$R' NUMERO=$N PATRONS=$p bash lancer.sh \
     '$OUT/direct/$p' 8879" 2> "$OUT/direct/$p/erreur.txt") \
    || echo "échec de $p (voir $OUT/direct/$p/erreur.txt)"
  N="$(ls "$OUT" | grep -c '^[0-9]' || true)"
done
