#!/usr/bin/env bash
# Refait les VRAIS appels à Claude de la fiche, sur l'hôte (la commande
# claude n'est pas dans l'image Docker) : Claude Code en mode non
# interactif, sans aucun outil, depuis un dossier vide, schéma JSON
# imposé. Données envoyées : entretiens FICTIFS seulement. Chaque
# réponse est enregistrée avec sa date, son modèle, son coût et
# l'empreinte du prompt.
#   bash appeler_claude.sh grille   # 2 propositions de grille (g1, g2)
#   bash appeler_claude.sh p1       # passe 1 : 12 entretiens codés
#   bash appeler_claude.sh p2       # passe 2 : les mêmes, à nouveau
# Les réponses varient d'un appel à l'autre : relancer change les
# chiffres de la fiche (tester_code.sh le signalera).
# REPONSES=<dossier> écrit ailleurs que dans reponses/.
# Réponses de la fiche (23/12/2026) : lancées avec l'intermédiaire
# neutre du dépôt en tête du PATH (outils/neutre/claude), qui ajoute
# une consigne de neutralité au prompt système et retire session_id :
#   PATH=<dépôt>/outils/neutre:$PATH bash appeler_claude.sh p1
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"

appel() {  # $1 : cible (E01…E12 ou grille), $2 : fichier de sortie
  local sys msg sch
  sys="$(python3 -I "$ICI/preparer.py" systeme "$1")"
  msg="$(python3 -I "$ICI/preparer.py" message "$1")"
  sch="$(python3 -I "$ICI/preparer.py" schema "$1")"
  (
# $sys grille, $sch schéma, $msg un entretien
cd "$NEUTRE" && claude -p "$msg" \
  --model claude-opus-5-6 --output-format json \
  --system-prompt "$sys" --json-schema "$sch" \
  --tools "" --strict-mcp-config \
  --setting-sources "" --no-session-persistence
  ) > "$NEUTRE/brut.json"
  python3 -I "$ICI/preparer.py" enregistrer "$1" "$VERSION" \
    < "$NEUTRE/brut.json" > "$NEUTRE/propre.json"
  mv "$NEUTRE/propre.json" "$2"
  echo "$(basename "$2") : $(python3 -I -c 'import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print(*r["modele"], r["cout_usd"], "USD")' "$2")"
}

mkdir -p "$OUT"
case "${1:?grille, p1 ou p2}" in
  grille) for g in g1 g2; do appel grille "$OUT/grille_$g.json"; done ;;
  p1|p2)  for i in $(seq -w 1 12); do
            appel "E$i" "$OUT/$1_E$i.json"; done ;;
  *) echo "argument inconnu : $1" >&2; exit 1 ;;
esac
