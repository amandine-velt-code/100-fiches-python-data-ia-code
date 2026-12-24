#!/usr/bin/env bash
# Lance un script ($1 : evaluer.py ou valider.py, suivi de ses arguments) contre le faux modèle
# local (aucun appel réseau, aucune clé). Sortie standard : celle du
# script ; sortie d'erreur : avertissements éventuels.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8886}"
cd "$ICI"
"$PY" -I faux_modele.py "$PORT" &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
ANTHROPIC_API_KEY=cle-factice ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT" \
  "$PY" -W "ignore:Tool 'relancer' not found:UserWarning" "$@"
