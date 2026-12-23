# Une fois par ordinateur : votre identité
git config --global user.name "Prénom Nom"
git config --global user.email moi@exemple.fr
# Branche principale : main (Git 2.28 ou plus)
git config --global init.defaultBranch main
# git pull fusionne si les historiques divergent
git config --global pull.rebase false
