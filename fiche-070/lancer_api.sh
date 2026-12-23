#!/usr/bin/env bash
# Lance api.py contre le faux serveur local (aucun appel réseau, aucune clé).
# Sortie standard : celle d'api.py ; /tmp/s51corps.txt : le corps reçu par le serveur.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8751}"
cd "$ICI"
"$PY" -I faux_serveur.py "$PORT" ${HORS_BORNES:+74} 2> /tmp/s51corps.txt &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
# pas de -I : api.py importe valider.py, dans le même dossier
ANTHROPIC_API_KEY=cle-factice ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT" \
  "$PY" -W error api.py
