#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# étape 1 : un clone Git propre (fiche 20)
s=$(git status --porcelain) || s="hors de Git"
if [ -n "$s" ]; then
  echo "Pas un clone Git propre." >&2; exit 1
fi
# étape 2 : données brutes intactes (fiche 92)
sha256sum --check --quiet donnees/SHA256SUMS
# étapes 4 et 5 : tests, puis tout recalculer
python -m pytest -q tests
rm -rf resultats && mkdir resultats
python scripts/analyse.py
quarto render chapitre.qmd --quiet
mv chapitre.html resultats/
# étape 6 : comparer à reference.txt
python scripts/certificat.py "$@" \
  | tee resultats/certificat.txt
