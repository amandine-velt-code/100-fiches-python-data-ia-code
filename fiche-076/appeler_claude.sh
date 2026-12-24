#!/usr/bin/env bash
# Refait le VRAI appel de l'agent de la fiche, sur l'hôte (la commande
# claude n'est pas dans l'image Docker) : Claude Code en mode non
# interactif (claude -p, compte de l'autrice), même prompt système et
# même question qu'agent.py, depuis un dossier vide, sans réglages
# personnels ni outil intégré ; seuls outils : ceux d'outils_labo.py,
# servis par serveur_mcp.py (FastMCP, Python de l'image via dk).
#   bash appeler_claude.sh essai_3   # -> traces_reelles/essai_3.json
# Traces de la fiche (23/12/2026) : avec l'intermédiaire neutre
# (PATH=<racine>/outils/neutre:$PATH), qui ajoute une consigne de
# neutralité au prompt système.
# Les réponses varient d'un appel à l'autre. TRACES=<dossier> écrit
# ailleurs que dans traces_reelles/.
# essai_1.json et essai_2.json (23/12/2026) : par ce script.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${TRACES:-$ICI/traces_reelles}"
NOM="${1:?donner un nom, ex. essai_3}"
NEUTRE="$(mktemp -d)"; trap 'rm -rf "$NEUTRE"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"
DK="$(command -v dk)"
AUTORISES="mcp__labo__decrire,mcp__labo__taux_echec"
OPTIONS=(--model claude-opus-5-6 --strict-mcp-config --tools ""
  --allowedTools "$AUTORISES" --permission-mode dontAsk
  --setting-sources "" --no-session-persistence
  --max-budget-usd 0.50 --output-format stream-json --verbose)

# prompt système et question : ceux d'agent.py, tels quels
python3 -I - "$ICI/agent.py" "$VERSION" "$AUTORISES" "${OPTIONS[@]}" \
  > "$NEUTRE/meta.json" <<'P'
import ast, json, sys
src, version, autorises, *options = sys.argv[1:]
v = {n.targets[0].id: ast.literal_eval(n.value)
     for n in ast.parse(open(src, encoding="utf-8").read()).body
     if isinstance(n, ast.Assign)
     and getattr(n.targets[0], "id", "") in ("SYSTEME", "question")}
json.dump({"outil": f"claude -p (Claude Code {version}) + MCP "
           "(serveur_mcp.py, FastMCP 4.2.11)",
           "systeme": v["SYSTEME"], "message": v["question"],
           "autorises": autorises.split(","), "options": options},
          sys.stdout, ensure_ascii=False)
P
# le serveur MCP : lancé par Claude Code, dans le dossier code/
cat > "$NEUTRE/mcp.json" <<J
{"mcpServers": {"labo": {"type": "stdio", "command": "bash",
  "args": ["-c", "cd '$ICI' && exec '$DK' 'PYTHONDONTWRITEBYTECODE=1 /tmp/viz/v/bin/python serveur_mcp.py'"]}}}
J
SYS="$(python3 -I -c 'import json,sys
print(json.load(open(sys.argv[1]))["systeme"])' "$NEUTRE/meta.json")"
Q="$(python3 -I -c 'import json,sys
print(json.load(open(sys.argv[1]))["message"])' "$NEUTRE/meta.json")"
(cd "$NEUTRE" && claude -p "$Q" --system-prompt "$SYS" \
   --mcp-config "$NEUTRE/mcp.json" "${OPTIONS[@]}" < /dev/null) \
  > "$NEUTRE/brut.jsonl"
mkdir -p "$OUT"
python3 -I "$ICI/trace_reelle.py" enregistrer "$NEUTRE/meta.json" \
  < "$NEUTRE/brut.jsonl" > "$NEUTRE/propre.json"
mv "$NEUTRE/propre.json" "$OUT/$NOM.json"
python3 -I "$ICI/trace_reelle.py" resumer "$OUT/$NOM.json"
