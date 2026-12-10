"""Vytvoří databázi znovu od začátku ze souborů schema.sql a data.sql.

Spuštění:  python init_db.py
POZOR: stávající databaze.db se smaže!
"""
import sqlite3
from pathlib import Path

SLOZKA = Path(__file__).parent
DATABAZE = SLOZKA / "databaze.db"

if DATABAZE.exists():
    DATABAZE.unlink()

db = sqlite3.connect(DATABAZE)
db.execute("PRAGMA foreign_keys = ON")

# executescript() provede více příkazů najednou. Tady je to v pořádku:
# spouštíme vlastní soubor, ne text od uživatele (vzpomeňte na SQL injection).
db.executescript((SLOZKA / "schema.sql").read_text(encoding="utf-8"))
db.executescript((SLOZKA / "data.sql").read_text(encoding="utf-8"))
db.commit()

for (tabulka,) in db.execute(
    "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
):
    pocet = db.execute(f"SELECT COUNT(*) FROM {tabulka}").fetchone()[0]
    print(f"{tabulka}: {pocet} řádků")

db.close()
print("Databáze vytvořena:", DATABAZE.name)
