#!/usr/bin/env bash
# Lance harnais.py contre le faux serveur local (aucun appel réseau, aucune
# clé), dans une copie de travail : lancer.sh <dossier> <réponse o|n> [port].
# Sortie standard : celle de harnais.py ; <dossier>/corps.txt : ce que le
# serveur a reçu ; trace.jsonl, memoire.md, relances.csv dans <dossier>.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-python3}"  # Python avec anthropic 2.24
D="$1"; REP="$2"; PORT="${3:-8871}"
mkdir -p "$D"
cp "$ICI"/outils_labo.py "$ICI"/outils_harnais.py "$ICI"/harnais.py \
   "$ICI"/echantillons.csv "$ICI"/memoire.md "$D/"
"$PY" -I "$ICI/faux_serveur.py" "$PORT" 2> "$D/corps.txt" &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
sleep 1
cd "$D"
printf '%s\n' "$REP" | ANTHROPIC_API_KEY=cle-factice \
  ANTHROPIC_BASE_URL="http://127.0.0.1:$PORT" \
  "$PY" -W error harnais.py  # pas de -I : importe les outils
