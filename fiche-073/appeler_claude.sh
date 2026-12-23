#!/usr/bin/env bash
# Fiche 73 (dans le dépôt du code du livre). Envoie au VRAI Claude les 28 requêtes de
# reclassement (14 questions x 2 sens de présentation des candidats),
# sur l'hôte (la commande claude n'est pas dans l'image Docker) :
# Claude Code en mode non interactif, sans aucun outil, depuis un
# dossier vide, schéma JSON imposé par --json-schema (mêmes options
# que la fiche 74). Données envoyées : passages et questions fictifs.
# 1. Dans l'image : dk '/tmp/viz/v/bin/python preparer.py \
#      reponses/requetes.jsonl'
# 2. Sur l'hôte : bash appeler_claude.sh        (les 28 cibles)
#    ou bash appeler_claude.sh CIBLE            (ex. q7-inv)
# Chaque réponse est enregistrée (reponses/CIBLE.json) avec sa date,
# son modèle, son coût, ses tokens et le prompt envoyé. Les réponses
# varient d'un appel à l'autre. REPONSES=<dossier> écrit ailleurs.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
REQ="${REQ:-$ICI/reponses/requetes.jsonl}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"

appel() {  # $1 : cible, $2 : fichier de sortie
  local sys msg sch
  sys="$(python3 -I "$ICI/reel.py" systeme "$1" "$REQ")"
  msg="$(python3 -I "$ICI/reel.py" message "$1" "$REQ")"
  sch="$(python3 -I "$ICI/reel.py" schema "$1" "$REQ")"
  (cd "$NEUTRE" && claude -p "$msg" \
    --model claude-opus-5-5 --output-format json \
    --system-prompt "$sys" --json-schema "$sch" \
    --tools "" --strict-mcp-config \
    --setting-sources "" --no-session-persistence < /dev/null
  ) > "$NEUTRE/brut.json"
  python3 -I "$ICI/reel.py" enregistrer "$1" "$VERSION" "$REQ" \
    < "$NEUTRE/brut.json" > "$NEUTRE/propre.json"
  mv "$NEUTRE/propre.json" "$2"
  echo "$(basename "$2") : $(python3 -I -c 'import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print(*r["modele"], r["cout_usd"], "USD", r["reponse"]["ordre"][:3])' "$2")"
}

mkdir -p "$OUT"
if [ $# -gt 0 ]; then PLAN="$1"
else PLAN="$(python3 -I "$ICI/reel.py" cibles "$REQ")"; fi
for c in $PLAN; do
  appel "$c" "$OUT/$c.json"
done
