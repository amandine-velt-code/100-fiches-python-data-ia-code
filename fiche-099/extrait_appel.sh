# un entretien (E06), depuis le dossier code/
e=E06
sys="$(python3 -I preparer.py systeme $e)"  # grille
sch="$(python3 -I preparer.py schema $e)"   # schéma
msg="$(python3 -I preparer.py message $e)"  # texte
NEUTRE="$(mktemp -d)"  # dossier vide : rien à lire
cd "$NEUTRE" && claude -p "$msg" \
  --model claude-opus-5-6 --output-format json \
  --system-prompt "$sys" --json-schema "$sch" \
  --tools "" --strict-mcp-config \
  --setting-sources "" --no-session-persistence
