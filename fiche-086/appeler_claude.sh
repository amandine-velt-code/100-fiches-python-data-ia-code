#!/usr/bin/env bash
# Refait les VRAIS appels à Claude de la fiche, sur l'hôte (la commande
# claude n'est pas dans l'image Docker) : Claude Code en mode non
# interactif, sans aucun outil, depuis un dossier vide, schéma JSON
# imposé, modèle figé. Données envoyées : FICTIVES seulement. Chaque
# réponse est enregistrée avec sa date, son modèle, son coût, ses
# jetons, son prompt et l'empreinte du prompt.
#   bash appeler_claude.sh q1   # question 1 (écart net), 10 fois
#   bash appeler_claude.sh q2   # même question (écart limite), 10 fois
#   bash appeler_claude.sh q3   # écart limite, Mann-Whitney imposé, 10 fois
#   bash appeler_claude.sh r    # 5 formulations de q1, 2 fois chacune
#   bash appeler_claude.sh q1 3 5   # essais 3 à 5 seulement
# 40 appels en tout. Les réponses varient d'un appel à l'autre :
# relancer change les chiffres de la fiche (tester_code.sh le dira).
# REPONSES=<dossier> écrit ailleurs que dans reponses/.
# Réponses de la fiche (23/12/2026) : lancées avec l'intermédiaire
# neutre du dépôt en tête du PATH (outils/neutre/claude), qui ajoute
# une consigne de neutralité au prompt système et retire session_id :
#   PATH=<dépôt>/outils/neutre:$PATH bash appeler_claude.sh q1
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"
PR() { python3 -I "$ICI/preparer.py" "$@"; }

appel() {  # $1 : cible (q1, q2, r1…r5), $2 : numéro d'essai
  local sys msg sch f
  sys="$(PR systeme)"; msg="$(PR message "$1")"; sch="$(PR schema)"
  f="$OUT/$1_$(printf %02d "$2").json"
  (
# même prompt, même modèle, aucun outil
cd "$NEUTRE" && claude -p "$msg" \
  --model claude-opus-5-6 --output-format json \
  --system-prompt "$sys" --json-schema "$sch" \
  --tools "" --strict-mcp-config \
  --setting-sources "" --no-session-persistence
  ) < /dev/null > "$NEUTRE/brut.json"
  PR enregistrer "$1" "$2" "$VERSION" \
    < "$NEUTRE/brut.json" > "$NEUTRE/propre.json"
  mv "$NEUTRE/propre.json" "$f"
  echo "$(basename "$f") : $(python3 -I -c 'import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print(*r["modele"], r["cout_usd"], "USD", r["reponse"]["test"],
      r["reponse"]["p_valeur"], r["reponse"]["conclusion"])' "$f")"
}

mkdir -p "$OUT"
case "${1:?q1, q2, q3 ou r}" in
  q1|q2|q3) for i in $(seq "${2:-1}" "${3:-10}"); do
           appel "$1" "$i"; done ;;
  r)     for i in 1 2; do for c in r1 r2 r3 r4 r5; do
           appel "$c" "$i"; done; done ;;
  *) echo "argument inconnu : $1" >&2; exit 1 ;;
esac
