"""Tailles sur disque, en Mo (non imprimé)."""
from pathlib import Path


def mo(fichiers):
    return sum(f.stat().st_size for f in fichiers) / 1e6


csv = mo(Path("livraisons").glob("*.csv"))
pq = mo(Path("lac/eau").glob("2026-0[1-6].parquet"))
db = mo([Path("eau.db")])
print(f"CSV {csv:.2f} | SQLite {db:.2f}"
      f" | Parquet {pq:.2f}")
