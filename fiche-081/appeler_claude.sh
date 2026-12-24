#!/usr/bin/env bash
# Rejoue le jeu de cas (et le juge) avec le VRAI Claude, sur l'hôte (la
# commande claude n'est pas dans l'image Docker) : Claude Code en mode
# non interactif (claude -p, compte de l'autrice), depuis un dossier
# vide, sans réglages personnels ni outil intégré. Données envoyées :
# les questions de cas.jsonl et les traces fictives, rien d'autre.
#   bash appeler_claude.sh agent c1 [FOIS]  # -> reponses/c1_1.json…
#   bash appeler_claude.sh agent tout       # 8 cas x 5 essais
#   bash appeler_claude.sh juge             # -> reponses/j01.json…
# Agent : prompt système d'agent.py, question de cas.jsonl ; seuls
# outils : ceux d'outils_labo.py, servis par serveur_mcp.py (FastMCP,
# Python de l'image via dk), comme la fiche 76. Juge : requêtes de
# juge.py captées par faux_modele.py (1. ci-dessous), --json-schema.
# 1. Dans l'image, capter les requêtes du juge :
#    dk 'rm -f reponses/requetes.jsonl; REQUETES=reponses/requetes.jsonl
#        bash lancer.sh valider.py'
# Les réponses varient d'un appel à l'autre. REPONSES=<dossier> écrit
# ailleurs que dans reponses/.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
REQ="${REQ:-$ICI/reponses/requetes.jsonl}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"
DK="$(command -v dk || echo dk)"  # dk : sur l'hôte
AUTORISES="mcp__labo__decrire,mcp__labo__taux_echec"
OPTIONS=(--model claude-opus-5-6 --strict-mcp-config --tools ""
  --allowedTools "$AUTORISES" --permission-mode dontAsk
  --setting-sources "" --no-session-persistence
  --max-budget-usd 0.50 --output-format stream-json --verbose)
cat > "$NEUTRE/mcp.json" <<J
{"mcpServers": {"labo": {"type": "stdio", "command": "bash",
  "args": ["-c", "cd '$ICI' && exec '$DK' 'PYTHONDONTWRITEBYTECODE=1 /tmp/viz/v/bin/python serveur_mcp.py'"]}}}
J

essai() {  # $1 : cas (c1…c8), $2 : numéro de l'essai
  local sys q
  sys="$(python3 -I "$ICI/reel.py" systeme)"
  q="$(python3 -I "$ICI/reel.py" question "$1")"
  python3 -I - "$1" "$2" "$VERSION" "$sys" "$q" "$AUTORISES" \
    "${OPTIONS[@]}" > "$NEUTRE/meta.json" <<'P'
import json, sys
cas, essai, version, systeme, message, autorises, *options = sys.argv[1:]
json.dump({"outil": f"claude -p (Claude Code {version}) + MCP "
           "(serveur_mcp.py, FastMCP 4.2.11)", "cas": cas,
           "essai": int(essai), "systeme": systeme, "message": message,
           "autorises": autorises.split(","), "options": options},
          sys.stdout, ensure_ascii=False)
P
  (cd "$NEUTRE" && claude -p "$q" --system-prompt "$sys" \
     --mcp-config "$NEUTRE/mcp.json" "${OPTIONS[@]}" < /dev/null) \
    > "$NEUTRE/brut.jsonl"
  python3 -I "$ICI/reel.py" enregistrer "$NEUTRE/meta.json" \
    < "$NEUTRE/brut.jsonl" > "$NEUTRE/propre.json"
  mv "$NEUTRE/propre.json" "$OUT/$1_$2.json"
  python3 -I "$ICI/reel.py" resumer "$OUT/$1_$2.json"
}

juge() {  # $1 : cible (j01…)
  local sys msg sch
  sys="$(python3 -I "$ICI/reel.py" jsysteme "$1" "$REQ")"
  msg="$(python3 -I "$ICI/reel.py" jmessage "$1" "$REQ")"
  sch="$(python3 -I "$ICI/reel.py" jschema "$1" "$REQ")"
  (cd "$NEUTRE" && claude -p "$msg" \
    --model claude-opus-5-6 --output-format json \
    --system-prompt "$sys" --json-schema "$sch" \
    --tools "" --strict-mcp-config \
    --setting-sources "" --no-session-persistence < /dev/null
  ) > "$NEUTRE/jbrut.json"
  python3 -I "$ICI/reel.py" jenregistrer "$1" "$VERSION" "$REQ" \
    < "$NEUTRE/jbrut.json" > "$NEUTRE/jpropre.json"
  mv "$NEUTRE/jpropre.json" "$OUT/$1.json"
  python3 -I -c 'import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print(r["cible"], r["reponse"], r["cout_usd"], "USD")' "$OUT/$1.json"
}

mkdir -p "$OUT"
case "${1:?agent ou juge}" in
  agent)
    if [ "${2:?cas ou tout}" = tout ]; then
      CAS="c1 c2 c3 c4 c5 c6 c7 c8"; FOIS=5
    else CAS="$2"; FOIS="${3:-1}"; fi
    for c in $CAS; do
      for m in $(seq 1 "$FOIS"); do
        [ -e "$OUT/${c}_$m.json" ] || essai "$c" "$m"  # pas deux fois
      done
    done ;;
  juge)
    for j in $(python3 -I "$ICI/reel.py" juges "$REQ"); do
      [ -e "$OUT/$j.json" ] || juge "$j"
    done ;;
  *) echo "argument inconnu : $1" >&2; exit 1 ;;
esac
