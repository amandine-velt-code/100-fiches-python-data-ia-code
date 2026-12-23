#!/usr/bin/env bash
# Lance les quatre patrons contre le faux serveur local (aucun appel
# réseau, aucune clé). Usage : bash lancer.sh <dossier de sortie> [port]
# Écrit <dossier>/sortie_<patron>.txt et <dossier>/requetes.txt
# (ce que le serveur a reçu, une ligne JSON par requête).
# PATRONS="chaine routage" : n'en lance qu'une partie. RELAIS=<dossier>
# ou REJOUER=reponses : vraies réponses (voir faux_serveur.py).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
PORT="${2:-8879}"
cd "$ICI"
"$PY" -I faux_serveur.py "$PORT" 2> "$OUT/requetes.txt" &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
export ANTHROPIC_API_KEY=cle-factice
export ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT"
for p in ${PATRONS:-chaine routage orchestrateur relecteur}; do
  # pas de -I : importe commun.py et donnees.py
  PYTHONDONTWRITEBYTECODE=1 "$PY" -W error "$p.py" > "$OUT/sortie_$p.txt"
done
