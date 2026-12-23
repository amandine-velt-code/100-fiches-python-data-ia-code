# R : créer renv.lock (paquets utilisés)
Rscript -e 'renv::init()'
# R : après l'ajout d'un paquet
Rscript -e 'renv::snapshot()'
# Python : projet simple, sans Git auto
uv init --no-package --vcs none
uv add pandas           # écrit uv.lock
# Chez un collègue : mêmes versions
Rscript -e 'renv::restore()'
uv sync
bash tout_relancer.sh   # puis tout relancer
