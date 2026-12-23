#!/usr/bin/env bash
# Fiche 68 : vérifie le cache puis lance comparer.py (Python 3.15).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
R="$(git -C "$ICI" rev-parse --path-format=absolute --git-common-dir)/.."
CACHE="${CACHE_MODELES:-$(cd "$R" && pwd)/sortie/cache-modeles}"
bash "$ICI/telecharger.sh" "$CACHE"
export LLAMA_BIN="$CACHE/llama-b13603/llama-b13603"
export MODELES="$CACHE/qwen3-0.6b"
cd "$ICI" && "$PY" comparer.py
