# Sur le cluster, dans le dossier où sont copiés
# analyse.tar et donnees/ (aucun démon, aucun root)
apptainer build analyse.sif \
  docker-archive:analyse.tar
apptainer exec --cleanenv \
  --bind "$PWD/donnees":/donnees:ro \
  analyse.sif python -s /app/analyse.py
# GPU : apptainer exec --nv analyse.sif nvidia-smi
