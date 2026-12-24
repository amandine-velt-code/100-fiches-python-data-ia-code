# même prompt, même modèle, aucun outil
cd "$NEUTRE" && claude -p "$msg" \
  --model claude-opus-5-6 --output-format json \
  --system-prompt "$sys" --json-schema "$sch" \
  --tools "" --strict-mcp-config \
  --setting-sources "" --no-session-persistence
