#!/usr/bin/env bash
# Scénario de la fiche 100 : la thèse est déposée (commit,
# tag, données archivées à part), puis refaite « trois ans
# plus tard » depuis un clone neuf ; enfin deux incidents.
# Usage : bash preuve.sh DOSSIER_DE_TRAVAIL > transcription
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
W="$1"
export PATH="/tmp/viz/v/bin:/opt/r46/bin:$PATH"
# terminal étroit (largeur de la colonne imprimée) ; pytest-asyncio
# de l'image ignoré (absent d'un projet de thèse)
export COLUMNS=46 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export GIT_AUTHOR_NAME="Doctorante" GIT_COMMITTER_NAME="Doctorante"
export GIT_AUTHOR_EMAIL="doctorante@exemple.org"
export GIT_COMMITTER_EMAIL="doctorante@exemple.org"
export GIT_AUTHOR_DATE="2026-12-18T10:00:00+01:00"
export GIT_COMMITTER_DATE="2026-12-18T10:00:00+01:00"
# --- le dépôt de la thèse (non imprimé) ---
cp -r "$ICI/these" "$W/depot"
cd "$W/depot"
chmod a-w donnees/brutes/*.csv
sha256sum --check --quiet donnees/SHA256SUMS
git init -q -b main
git add .
git commit -q -m "Chapitre 3 : code, empreintes, référence"
git tag depot-these
tar cf "$W/donnees-zenodo.tar" donnees/brutes
cd "$W"
# --- la séance imprimée ---
run() { printf '$ %s\n' "$1"; eval "$1" 2>&1 || true; }
run "git clone -q depot these-2029 && cd these-2029"
run "git checkout -q depot-these   # tag du dépôt"
run "tar xf ../donnees-zenodo.tar  # données (DOI)"
run "bash refaire.sh"
run "sed -i 's/,53.1$/,53.0/' donnees/brutes/*2025.csv"
run "bash refaire.sh"
