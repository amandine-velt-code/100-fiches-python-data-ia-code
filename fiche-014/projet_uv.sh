uv init --no-package analyse   # + dépôt Git
cd analyse
# note pandas (pyproject.toml), crée uv.lock
uv add pandas
uv run main.py   # met .venv à jour, exécute
uv tree          # qui dépend de quoi
