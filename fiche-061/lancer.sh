#!/usr/bin/env bash
# Lance le service (servir.py, port 8861), l'interroge avec httpx
# (interroger.py), puis l'arrête. À lancer dans un dossier qui contient
# modele.joblib et modele.json (après sauver.py). Le journal des
# prédictions est écrit dans predictions.log.
set -euo pipefail
PY="${PY:-python}"
"$PY" -E -s -W error servir.py 2> service.err & S=$!
trap 'kill $S 2>/dev/null || true' EXIT
for _ in $(seq 100); do       # attendre que le port réponde
  "$PY" -c "import socket
socket.create_connection(('127.0.0.1', 8861))" 2>/dev/null && break
  sleep 0.1
done
"$PY" -E -s -W error interroger.py
