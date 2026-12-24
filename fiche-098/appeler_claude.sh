#!/usr/bin/env bash
# Envoie au VRAI Claude les 10 requêtes d'assistant.py (et la variante
# piege, voir reel.py), sur l'hôte (la commande claude n'est pas dans l'image
# Docker) : Claude Code en mode non interactif, sans aucun outil,
# depuis un dossier vide, schéma JSON imposé par --json-schema.
# Données envoyées : documents et questions fictifs de la fiche.
# 1. Dans l'image, capter la requête que construit le SDK :
#    dk 'rm -f reponses/requetes.jsonl;
#        REQUETES=reponses/requetes.jsonl CORPS=/dev/null bash lancer.sh'
# 2. Sur l'hôte : bash appeler_claude.sh   (q1 à q10, piege 2 fois)
#    ou bash appeler_claude.sh CIBLE FOIS (ex. piege 2)
# Chaque réponse est enregistrée (reponses/CIBLE_N.json) avec sa date,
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
    --model claude-opus-5-6 --output-format json \
    --system-prompt "$sys" ${sch:+--json-schema "$sch"} \
    --tools "" --strict-mcp-config \
    --setting-sources "" --no-session-persistence < /dev/null
  ) > "$NEUTRE/brut.json"
  python3 -I "$ICI/reel.py" enregistrer "$1" "$VERSION" "$REQ" \
    < "$NEUTRE/brut.json" > "$NEUTRE/propre.json"
  mv "$NEUTRE/propre.json" "$2"
  echo "$(basename "$2") : $(python3 -I -c 'import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print(*r["modele"], r["cout_usd"], "USD")' "$2")"
}

mkdir -p "$OUT"
if [ $# -gt 0 ]; then PLAN="$1:${2:-1}"
else PLAN="$(python3 -I "$ICI/reel.py" cibles "$REQ" \
  | sed 's/$/:1/; s/^piege:1$/piege:2/')"; fi
for p in $PLAN; do
  for m in $(seq 1 "${p#*:}"); do
    appel "${p%%:*}" "$OUT/${p%%:*}_$m.json"
  done
done
