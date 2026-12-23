#!/usr/bin/env bash
# Lance les deux agents contre le faux serveur local (aucun appel
# réseau, aucune clé) : sdk/agent.py (fiche 76, inchangé) puis
# agent_pai.py. Écrit leurs sorties et les requêtes reçues dans $OUT,
# puis compare les requêtes (sortie standard).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-python3}"
PORT="${PORT:-8881}"
OUT="${OUT:-$(mktemp -d)}"
cd "$ICI"
export ANTHROPIC_API_KEY=cle-factice
export ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT"
# $1 : nom ; $2… : commande de l'agent
lancer() {
  local nom=$1; shift
  rm -f "$OUT/req_$nom.jsonl"
  "$PY" -I faux_serveur.py "$PORT" "$OUT/req_$nom.jsonl" &
  local serveur=$!
  sleep 1
  "$@" > "$OUT/sortie_$nom.txt" || { kill $serveur; return 1; }
  kill $serveur; wait $serveur 2>/dev/null || true
}
lancer sdk "$PY" -W error sdk/agent.py   # importe sdk/outils_labo.py
lancer pai "$PY" -W error agent_pai.py
"$PY" -I comparer.py "$OUT/req_sdk.jsonl" "$OUT/req_pai.jsonl"
echo "Sorties des agents et requêtes : $OUT" >&2
