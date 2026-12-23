#!/usr/bin/env bash
# Lance generation.py contre le faux serveur local (aucun appel réseau, aucune
# clé). Sortie standard : celle de generation.py ; $CORPS : ce que le serveur a reçu.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8874}"
CORPS="${CORPS:-/tmp/s74corps.txt}"
cd "$ICI"
"$PY" -I faux_serveur.py "$PORT" 2> "$CORPS" &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
ANTHROPIC_API_KEY=cle-factice ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT" \
  "$PY" -W error generation.py  # pas de -I : importe recherche.py
