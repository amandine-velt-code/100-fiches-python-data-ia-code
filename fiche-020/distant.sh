# Une fois : relier au dépôt de la forge
URL=https://github.com/moi/essai-ble.git
# origin : nom court du dépôt distant
git remote add origin "$URL"
# -u : main suivra origin/main
git push -u origin main

# À chaque séance de travail
git pull     # récupérer d'abord
git push     # envoyer ses commits

# Sur un autre ordinateur
git clone https://github.com/moi/essai-ble.git
