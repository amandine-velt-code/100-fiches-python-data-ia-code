#!/usr/bin/env bash
# Refait le VRAI appel de l'agent de la fiche, sur l'hôte (la commande
# claude n'est pas dans l'image Docker) : Claude Code en mode non
# interactif (claude -p, compte de l'autrice), même prompt système et
# même message (notes comprises) que harnais.py, depuis un dossier vide,
# sans réglages personnels ni outil intégré ; seuls outils : ceux
# d'outils_harnais.py, servis par serveur_mcp.py (FastMCP, Python de
# l'image via dk) dans un BAC À SABLE jetable (copie des fichiers sous
# sortie/, effacée à la fin) : rien n'est écrit dans code/.
#   bash appeler_claude.sh refus refus
#     relancer() visible mais non autorisé : Claude Code le refuse
#   bash appeler_claude.sh humain_n humain_n
#     relancer() autorisé ; l'« humain » répond n (variable HUMAIN)
# Traces de la fiche (23/12/2026) : avec l'intermédiaire neutre
# (PATH=<racine>/outils/neutre:$PATH), qui ajoute une consigne de
# neutralité au prompt système.
# Les réponses varient d'un appel à l'autre. TRACES=<dossier> écrit
# ailleurs que dans traces_reelles/.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="${TRACES:-$ICI/traces_reelles}"
MODE="${1:?refus ou humain_n}"; NOM="${2:?donner un nom, ex. essai_3}"
RACINE="$(git -C "$ICI" rev-parse --show-toplevel)"
mkdir -p "$RACINE/sortie"   # monté dans l'image (dk), ignoré par Git
NEUTRE="$(mktemp -d)"; BAC="$(mktemp -d "$RACINE/sortie/bac77.XXXX")"
trap 'rm -rf "$NEUTRE" "$BAC"' EXIT
VERSION="$(claude --version | cut -d' ' -f1)"
DK="$(command -v dk)"
case "$MODE" in
  refus)    AUTORISES="mcp__labo__lister_echecs,mcp__labo__noter" ;;
  humain_n) AUTORISES="mcp__labo__lister_echecs,mcp__labo__relancer,mcp__labo__noter" ;;
  *) echo "mode inconnu : $MODE" >&2; exit 1 ;;
esac
OPTIONS=(--model claude-opus-5-6 --strict-mcp-config --tools ""
  --allowedTools "$AUTORISES" --permission-mode dontAsk
  --setting-sources "" --no-session-persistence
  --max-budget-usd 0.50 --output-format stream-json --verbose)
cp "$ICI"/outils_labo.py "$ICI"/outils_harnais.py "$ICI"/serveur_mcp.py \
   "$ICI"/echantillons.csv "$ICI"/memoire.md "$BAC/"

# prompt système et message : ceux de harnais.py, notes comprises
python3 -I - "$ICI/harnais.py" "$BAC/memoire.md" "$VERSION" "$MODE" \
  "$AUTORISES" "${OPTIONS[@]}" > "$NEUTRE/meta.json" <<'P'
import ast, json, sys
src, memoire, version, mode, autorises, *options = sys.argv[1:]
v = {n.targets[0].id: n.value
     for n in ast.parse(open(src, encoding="utf-8").read()).body
     if isinstance(n, ast.Assign)
     and getattr(n.targets[0], "id", "") in ("SYSTEME", "debut")}
notes = open(memoire, encoding="utf-8").read()
debut = eval(compile(ast.Expression(v["debut"]), src, "eval"),
             {"notes": notes})
json.dump({"outil": f"claude -p (Claude Code {version}) + MCP "
           "(serveur_mcp.py, FastMCP 4.2.11)",
           "systeme": ast.literal_eval(v["SYSTEME"]), "message": debut,
           "autorises": autorises.split(","), "options": options,
           "en_plus": {"mode": mode}},
          sys.stdout, ensure_ascii=False)
P
# le serveur MCP : lancé par Claude Code, dans le bac à sable
HUMAIN=n   # réponse de l'« humain » à relancer() (mode humain_n)
cat > "$NEUTRE/mcp.json" <<J
{"mcpServers": {"labo": {"type": "stdio", "command": "bash",
  "args": ["-c", "cd '$BAC' && exec '$DK' 'HUMAIN=$HUMAIN PYTHONDONTWRITEBYTECODE=1 /tmp/viz/v/bin/python serveur_mcp.py'"]}}}
J
SYS="$(python3 -I -c 'import json,sys
print(json.load(open(sys.argv[1]))["systeme"])' "$NEUTRE/meta.json")"
MSG="$(python3 -I -c 'import json,sys
print(json.load(open(sys.argv[1]))["message"], end="")' "$NEUTRE/meta.json")"
(cd "$NEUTRE" && claude -p "$MSG" --system-prompt "$SYS" \
   --mcp-config "$NEUTRE/mcp.json" "${OPTIONS[@]}" < /dev/null) \
  > "$NEUTRE/brut.jsonl"
# ce que les outils ont laissé dans le bac à sable
python3 -I - "$NEUTRE/meta.json" "$BAC" <<'P'
import json, sys
from pathlib import Path
m, bac = json.load(open(sys.argv[1])), Path(sys.argv[2])
lire = lambda f: (bac / f).read_text("utf-8") \
    if (bac / f).exists() else None
m["en_plus"]["bac_a_sable"] = {f: lire(f) for f in
    ("memoire.md", "accord.txt", "relances.csv")}
json.dump(m, open(sys.argv[1], "w"), ensure_ascii=False)
P
mkdir -p "$OUT"
python3 -I "$ICI/trace_reelle.py" enregistrer "$NEUTRE/meta.json" \
  < "$NEUTRE/brut.jsonl" > "$NEUTRE/propre.json"
mv "$NEUTRE/propre.json" "$OUT/$NOM.json"
python3 -I "$ICI/trace_reelle.py" resumer "$OUT/$NOM.json"
