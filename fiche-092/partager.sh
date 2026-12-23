#!/usr/bin/env bash
# Sert le dossier lac/ par HTTP (port 8892), puis
# recevoir.py et distant.py le lisent (non imprimé).
set -euo pipefail
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8892}"
"$PY" -m http.server "$PORT" --bind 127.0.0.1 \
  --directory lac >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV' EXIT
for i in $(seq 50); do
  "$PY" -c "import httpx; httpx.get('http://127.0.0.1:$PORT/')" \
    2>/dev/null && break
  sleep 0.1
done
"$PY" recevoir.py "http://127.0.0.1:$PORT"
"$PY" distant.py "http://127.0.0.1:$PORT" >&2
