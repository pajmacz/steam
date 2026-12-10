"""Ukázkový informační systém „Školní knihovna“ – Flask + SQLite.

Spuštění:
    python init_db.py     (jen poprvé nebo po změně schema.sql / data.sql)
    python app.py         → otevřít http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, abort, render_template

app = Flask(__name__)
DATABAZE = Path(__file__).parent / "databaze.db"


def get_db():
    """Otevře spojení s databází."""
    db = sqlite3.connect(DATABAZE)
    db.row_factory = sqlite3.Row            # sloupce jménem: radek["nazev"]
    db.execute("PRAGMA foreign_keys = ON")  # bez toho SQLite cizí klíče nehlídá
    return db


# ---------- Seznam: READ všech záznamů ----------
@app.route("/")
def index():
    db = get_db()
    knihy = db.execute(
        "SELECT id, nazev, autor, rok, dostupna FROM knihy ORDER BY nazev"
    ).fetchall()
    db.close()
    return render_template("index.html", knihy=knihy)


# ---------- Detail: READ jednoho záznamu podle id v URL ----------
@app.route("/kniha/<int:kniha_id>")
def kniha(kniha_id):
    db = get_db()
    kniha = db.execute(
        "SELECT * FROM knihy WHERE id = ?", (kniha_id,)
    ).fetchone()

    if kniha is None:
        db.close()
        abort(404)  # kniha s tímto id neexistuje

    # JOIN: místo čísla ctenar_id chceme zobrazit jméno čtenáře
    vypujcky = db.execute(
        """
        SELECT v.datum_vypujcky, c.jmeno, c.trida
        FROM vypujcky AS v
        JOIN ctenari AS c ON c.id = v.ctenar_id
        WHERE v.kniha_id = ?
        ORDER BY v.datum_vypujcky DESC
        """,
        (kniha_id,),
    ).fetchall()
    db.close()
    return render_template("kniha.html", kniha=kniha, vypujcky=vypujcky)


# ---------- Seznam s JOINem přes tři tabulky ----------
@app.route("/vypujcky")
def vypujcky():
    db = get_db()
    radky = db.execute(
        """
        SELECT v.datum_vypujcky, k.id AS kniha_id, k.nazev, c.jmeno, c.trida
        FROM vypujcky AS v
        JOIN knihy   AS k ON k.id = v.kniha_id
        JOIN ctenari AS c ON c.id = v.ctenar_id
        ORDER BY v.datum_vypujcky DESC
        """
    ).fetchall()
    db.close()
    return render_template("vypujcky.html", vypujcky=radky)

@app.route("/ctenar")
def ctenar():
    db = get_db()
    ctenari = db.execute(
        """
        SELECT c.jmeno, c.trida, COUNT(v.kniha_id) AS pocet_vypujcek
        FROM ctenari AS c
        LEFT JOIN vypujcky AS v ON c.id = v.ctenar_id
        GROUP BY c.id, c.jmeno, c.trida
        ORDER BY c.jmeno
        """
    ).fetchall()
    db.close()
    return render_template("ctenar.html", ctenari=ctenari)

if __name__ == "__main__":
    app.run(debug=True)
