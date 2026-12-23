# 1. Construire (-t nom:étiquette ; . : ce dossier)
docker build -t fiche91-analyse:1.0 .
# 2. Lancer, données montées en lecture seule
docker run --rm \
  -v "$PWD/donnees":/donnees:ro \
  fiche91-analyse:1.0
# 3. Sans -v, le conteneur ne voit pas le disque
docker run --rm fiche91-analyse:1.0 \
  || echo "code de sortie : $?"
# 4. L'image dans un fichier, pour le cluster
docker save fiche91-analyse:1.0 > analyse.tar
wc -c < analyse.tar    # taille en octets
