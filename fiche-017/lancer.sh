#!/usr/bin/env bash
# Lance le serveur local, puis parallele.py contre lui.
# Sortie : code/sortie_parallele.txt (ou $SORTIE)
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
PORT="${PORT:-8817}"
export METEO_CLE=cle-factice METEO_URL="http://127.0.0.1:$PORT"
cd "$ICI"
"$PY" -I serveur.py "$PORT" &
SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
# attendre que le serveur réponde
for _ in $(seq 50); do
  "$PY" -I -c "import socket; socket.create_connection(('127.0.0.1', $PORT))" 2>/dev/null && break
  sleep 0.1
done
"$PY" -I -W error parallele.py > "${SORTIE:-sortie_parallele.txt}"
# nombre maximal de requêtes simultanées vu par le serveur (non imprimé)
"$PY" -I -c "import urllib.request as u
print(u.urlopen('http://127.0.0.1:$PORT/stats').read().decode())" \
  > "${STATS:-/dev/null}"
