# Installer les outils (environnements, fiche 14)
uv add --dev ruff mypy

uv run ruff check --fix .  # signale, corrige
uv run ruff format .       # met en forme
uv run mypy .              # vérifie les types
