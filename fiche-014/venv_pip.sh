# Créer l'environnement, puis l'activer
python3 -m venv .venv
source .venv/bin/activate   # macOS, Linux
# Installer, vérifier, noter les versions
python -m pip install pandas
python -c "import sys; print(sys.prefix)"
python -m pip freeze > requirements.txt
grep pandas requirements.txt
# Refaire l'installation à partir de la liste
python -m pip install -r requirements.txt
deactivate                  # quitter
