#!/usr/bin/env bash
# Rejoue la boucle de la page 2 dans un dépôt Git
# temporaire, sans assistant ni modèle :
# test rouge, modification, diff, vert, commits.
# Usage : bash demo.sh <dossier des sorties>
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
OUT="$(cd "$1" && pwd)"
PY="${PY:-/tmp/viz/v/bin/python}"
export PATH="$(dirname "$PY"):$PATH"
# identité et dates fixes : sorties identiques
export GIT_AUTHOR_NAME="A. Velt" GIT_COMMITTER_NAME="A. Velt"
export GIT_AUTHOR_EMAIL="a@exemple.fr"
export GIT_COMMITTER_EMAIL="a@exemple.fr"
export GIT_AUTHOR_DATE="2026-12-22T10:00:00+01:00"
export GIT_COMMITTER_DATE="$GIT_AUTHOR_DATE"
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export PYTHONDONTWRITEBYTECODE=1 COLUMNS=50
# extensions de l'image sans rapport avec la fiche
export PYTEST_ADDOPTS="-p no:asyncio -p no:cacheprovider"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
P="$ICI/projet"
cp -r "$P/CLAUDE.md" "$P/.claude" "$P/.githooks" \
      "$P/.gitignore" "$P/gain.py" "$P/tests" "$T/"
cd "$T"
# durées retirées (seules parties variables)
propre() { sed -E "s# in [0-9.]+s##; s#$T/##"; }
git init -q -b main
git config core.hooksPath .githooks
git add -A
git commit -q -m "Gain moyen par groupe" >/dev/null 2>&1
git switch -q -c ignorer-99
# 1. le test d'abord : rouge
cat "$P/test_ajout.py" >> tests/test_gain.py
{ python -m pytest -q --tb=short -rN || true; } | propre \
  > "$T/rouge.txt"
# extrait imprimé : où, quoi, bilan
grep -E '^\.F|:22: in|^E   assert|^[0-9]+ failed' "$T/rouge.txt" \
  > "$OUT/sortie_rouge.txt"
# 2. la modification proposée (ici écrite à la main)
cp "$P/gain_v2.py" gain.py
git diff -U1 gain.py > "$OUT/sortie_diff.txt"
python -m pytest -q | propre > "$T/vert.txt"
grep -qx "2 passed" "$T/vert.txt"
# 3. indexer morceau par morceau, puis committer
printf 'y\n' | git add -p gain.py >/dev/null
git add tests/test_gain.py
test -z "$(git diff)"
git commit -m "Ignore les -99 (non mesuré)" 2>&1 | propre \
  > "$OUT/sortie_commit.txt"
# 4. un .env indexé par erreur : refusé
echo "CLE_API=factice" > .env
git add -f .env
{ git commit -m "Essai" 2>&1 || echo "(commit refusé)"; } \
  | propre > "$OUT/sortie_commit_env.txt"
git log --oneline > "$OUT/sortie_log.txt"
