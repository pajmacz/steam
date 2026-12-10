"""Informační systém o hrách a jejich hodnocení – Flask + SQLite."""
import sqlite3
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)
DATABAZE = Path(__file__).parent / "databaze.db"


def get_db():
    db = sqlite3.connect(DATABAZE)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


@app.route("/")
def index():
    db = get_db()
    hry = db.execute(
        """
        SELECT h.id,
               h.nazev,
               h.zanr,
               h.dostupna,
               h.demo,
               ROUND(AVG(hod.doporucuje) * 100, 1) AS prumerne_hodnoceni,
               COUNT(hod.id) AS pocet_hodnoceni
        FROM hra AS h
        LEFT JOIN hodnoceni AS hod ON hod.hra_id = h.id
        GROUP BY h.id, h.nazev, h.zanr, h.dostupna, h.demo
        ORDER BY h.nazev
        """
    ).fetchall()
    db.close()
    return render_template("index.html", hry=hry)


@app.route("/hra/<int:hra_id>")
def hra(hra_id):
    db = get_db()
    hra = db.execute(
        """
        SELECT h.*,
               ROUND(AVG(hod.doporucuje) * 100, 1) AS prumerne_hodnoceni,
               COUNT(hod.id) AS pocet_hodnoceni
        FROM hra AS h
        LEFT JOIN hodnoceni AS hod ON hod.hra_id = h.id
        WHERE h.id = ?
        GROUP BY h.id
        """,
        (hra_id,),
    ).fetchone()

    if hra is None:
        db.close()
        abort(404)

    hodnoceni = db.execute(
        """
        SELECT doporucuje, pocet_hodin, obsahuje_text
        FROM hodnoceni
        WHERE hra_id = ?
        ORDER BY id
        """,
        (hra_id,),
    ).fetchall()
    db.close()
    return render_template("hra.html", hra=hra, hodnoceni=hodnoceni)


@app.route("/rating", methods=["GET", "POST"])
def rating():
    db = get_db()

    if request.method == "POST":
        hra_id_text = request.form.get("hra_id", "")
        doporucuje = request.form.get("doporucuje")
        pocet_hodin_text = request.form.get("pocet_hodin", "").strip()
        obsahuje_text = 1 if request.form.get("obsahuje_text") == "1" else 0

        try:
            hra_id = int(hra_id_text)
        except ValueError:
            db.close()
            abort(400)

        exists = db.execute(
            "SELECT 1 FROM hra WHERE id = ?", (hra_id,)
        ).fetchone()
        if exists is None:
            db.close()
            abort(404)

        if doporucuje not in ("0", "1"):
            db.close()
            abort(400)

        pocet_hodin = None
        if pocet_hodin_text:
            try:
                pocet_hodin = int(pocet_hodin_text)
            except ValueError:
                db.close()
                abort(400)

            if pocet_hodin <= 0:
                db.close()
                abort(400)

        db.execute(
            """
            INSERT INTO hodnoceni (hra_id, doporucuje, pocet_hodin, obsahuje_text)
            VALUES (?, ?, ?, ?)
            """,
            (hra_id, int(doporucuje), pocet_hodin, obsahuje_text),
        )
        db.commit()
        db.close()
        return redirect(url_for("rating"))

    hry = db.execute(
        "SELECT id, nazev FROM hra ORDER BY nazev"
    ).fetchall()
    db.close()
    return render_template("rating.html", hry=hry)


if __name__ == "__main__":
    app.run(debug=True)
