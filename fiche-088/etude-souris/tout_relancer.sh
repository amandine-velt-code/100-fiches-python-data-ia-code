#!/usr/bin/env bash
# Relance toute l'analyse, des données brutes
# aux résultats ; arrêt à la 1re erreur.
set -euo pipefail
cd "$(dirname "$0")"   # dossier du script
rm -rf resultats       # effacé sans corbeille
mkdir resultats
# R, avec les paquets de renv.lock
Rscript scripts/01_nettoyer.R
# Python, avec les paquets de uv.lock
uv run python scripts/02_resumer.py
echo "Terminé : voir resultats/"
