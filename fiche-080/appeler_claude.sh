#!/usr/bin/env bash
# Pose au VRAI Claude la tâche d'agent_pai.py, sur l'hôte (la commande
# claude n'est pas dans l'image Docker) : Claude Code en mode non
# interactif (claude -p, compte de l'autrice), depuis un dossier vide,
# sans réglages personnels ni outil intégré ; seuls outils : ceux
# d'outils_pai.py (servis, à l'identique, par serveur_mcp.py via dk) ;
# sortie imposée : le schéma de Verdict envoyé par Pydantic AI.
# 1. Dans l'image, capter la requête de Pydantic AI :
#    dk 'OUT=$(mktemp -d) PY=/tmp/viz/v/bin/python bash lancer.sh \
#        >/dev/null; head -1 $OUT/req_pai.jsonl | …'  (voir tester_code.sh)
# 2. Sur l'hôte : bash appeler_claude.sh essai_1
# essai_1.json (23/12/2026) : avec l'intermédiaire neutre
# (PATH=<racine>/outils/neutre:$PATH), qui ajoute une consigne de
# neutralité au prompt système.
# La réponse varie d'un appel à l'autre.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${REPONSES:-$ICI/reponses}"
NOM="${1:?donner un nom, ex. essai_1}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"
DK="$(command -v dk || echo dk)"  # dk : sur l'hôte
AUTORISES="mcp__labo__decrire,mcp__labo__taux_echec,StructuredOutput"
SCH="$(python3 -I "$ICI/reel.py" schema)"
OPTIONS=(--model claude-opus-5-6 --strict-mcp-config --tools ""
  --allowedTools "$AUTORISES" --permission-mode dontAsk
  --setting-sources "" --no-session-persistence
  --max-budget-usd 0.50 --output-format stream-json --verbose)
SYS="$(python3 -I "$ICI/reel.py" systeme)"
Q="$(python3 -I "$ICI/reel.py" question)"
python3 -I - "$VERSION" "$SYS" "$Q" "$SCH" "$AUTORISES" \
  "${OPTIONS[@]}" > "$NEUTRE/meta.json" <<'P'
import json, sys
version, systeme, message, schema, autorises, *options = sys.argv[1:]
json.dump({"outil": f"claude -p (Claude Code {version}) + MCP "
           "(serveur_mcp.py, FastMCP 4.2.11)", "systeme": systeme,
           "message": message, "schema": json.loads(schema),
           "autorises": autorises.split(","), "options": options},
          sys.stdout, ensure_ascii=False)
P
cat > "$NEUTRE/mcp.json" <<J
{"mcpServers": {"labo": {"type": "stdio", "command": "bash",
  "args": ["-c", "cd '$ICI' && exec '$DK' 'PYTHONDONTWRITEBYTECODE=1 /tmp/viz/v/bin/python serveur_mcp.py'"]}}}
J
(cd "$NEUTRE" && claude -p "$Q" --system-prompt "$SYS" \
   --json-schema "$SCH" --mcp-config "$NEUTRE/mcp.json" \
   "${OPTIONS[@]}" < /dev/null) > "$NEUTRE/brut.jsonl"
mkdir -p "$OUT"
python3 -I "$ICI/reel.py" enregistrer "$NEUTRE/meta.json" \
  < "$NEUTRE/brut.jsonl" > "$NEUTRE/propre.json"
mv "$NEUTRE/propre.json" "$OUT/$NOM.json"
python3 -I "$ICI/reel.py" resumer "$OUT/$NOM.json"
