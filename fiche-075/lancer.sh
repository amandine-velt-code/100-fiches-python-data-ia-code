#!/usr/bin/env bash
# Lance agent.py contre le faux serveur local (aucun appel réseau, aucune clé).
# Sortie standard : celle d'agent.py ; /tmp/s53corps.txt : ce que le serveur a reçu.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8753}"
cd "$ICI"
"$PY" -I faux_serveur.py "$PORT" 2> /tmp/s53corps.txt &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
ANTHROPIC_API_KEY=cle-factice ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT" \
  "$PY" -W error agent.py  # pas de -I : importe outils.py
