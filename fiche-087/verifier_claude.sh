#!/usr/bin/env bash
# Vérifie .claude/settings.json avec le vrai Claude
# Code (`claude doctor`), sur l'hôte (claude n'est
# pas dans l'image Docker). HOME jetable : aucune
# connexion, aucun modèle appelé, configuration de
# l'utilisateur intacte. Écrit sortie_doctor.txt.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/h" "$T/p"
cp -r "$ICI/projet/." "$T/p/"
# dossier marqué « de confiance » dans le HOME jetable
printf '{"projects": {"%s": {"hasTrustDialogAccepted": true}}}' \
  "$T/p" > "$T/h/.claude.json"
doc() { (cd "$T/p" && env -i PATH="$PATH" HOME="$T/h" \
  TERM=dumb timeout 120 claude doctor </dev/null 2>&1); }
{
  echo "claude $(claude --version | cut -d' ' -f1)"
  # 1. le fichier de la fiche : aucune entrée rejetée
  if doc | grep -q "Invalid settings"; then
    echo "settings.json : entrées rejetées"; exit 1
  fi
  echo "settings.json : aucune entrée rejetée"
  # 2. contre-épreuve : une règle mal formée est vue
  sed -i 's#"Edit(/tests/\*\*)"#"Edit(/tests/**) x"#' \
    "$T/p/.claude/settings.json"
  doc | grep -o 'Invalid permission rule "[^"]*" was skipped'
} | sed "s#$T#…#g"
