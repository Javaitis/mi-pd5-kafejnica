"""Kafejnīcas „Pupiņa” serveris: REST API un statiskie faili.

Palaišana: python app.py, pēc tam pārlūkā http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

MAPE = Path(__file__).resolve().parent
STATIC = MAPE / "static"

# Atļautie statusi pareizajā secībā (P1: maina tikai par vienu soli uz priekšu)
STATUSI = ["jauns", "gatavo", "gatavs", "izsniegts"]
MAX_VARDS = 40

app = Flask(__name__, static_folder=None)
app.config.setdefault("KAFEJNICA_DB", "kafejnica.db")
app.json.ensure_ascii = False  # JSON rāda latviešu burtus, nevis \u kodus


# ---------- Datu bāze ----------

def izveidot_db(db):
    """Izveido tabulas un ielādē sākuma datus."""
    for fails in ("shema.sql", "sakuma_dati.sql"):
        db.executescript((MAPE / fails).read_text(encoding="utf-8"))


def savienojums():
    """Atver savienojumu ar datu bāzi; ja faila nav, to izveido."""
    cels = Path(app.config["KAFEJNICA_DB"])  # ceļu nolasa katru reizi
    if not cels.is_absolute():
        cels = MAPE / cels
    jauns = not cels.exists()
    db = sqlite3.connect(cels)
    db.row_factory = sqlite3.Row  # rindas var lasīt pēc kolonnas nosaukuma
    db.execute("PRAGMA foreign_keys = ON")
    if jauns:
        izveidot_db(db)
    return db


# ---------- Palīgfunkcijas ----------

def kluda(teksts, kods=400):
    """Kļūdas atbilde: {"kluda": "..."} ar statusa kodu."""
    return jsonify({"kluda": teksts}), kods


def ir_vesels(v):
    """Vai vērtība ir vesels skaitlis (true/false neskaitās)."""
    return isinstance(v, int) and not isinstance(v, bool)


def pasutijums_json(db, pid):
    """Nolasa pasūtījumu ar rindām un kopsummu; ja tā nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?", (pid,)
    ).fetchone()
    if p is None:
        return None
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pid,),
    ).fetchall()
    rindas = [dict(r) for r in rindas]
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": rindas,
        "kopsumma_centi": sum(r["daudzums"] * r["cena_centi"] for r in rindas),
    }


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """Ēdienkarte: tikai pieejamie ēdieni (P3), pēc kategorijas un cenas."""
    db = savienojums()
    try:
        rindas = db.execute(
            "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
            "WHERE pieejams = 1 ORDER BY kategorija, cena_centi"
        ).fetchall()
    finally:
        db.close()
    return jsonify([dict(r) for r in rindas]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """Izveido pasūtījumu. Vispirms pārbauda visu, tad saglabā vienā transakcijā (P4)."""
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Pieprasījumam jābūt JSON objektam.")

    # Klienta vārds (P5: atstarpes sākumā un beigās noņem, garumu skaita pēc tam)
    klients = dati.get("klients")
    if not isinstance(klients, str) or not klients.strip():
        return kluda("Ievadi klienta vārdu.")
    klients = klients.strip()
    if len(klients) > MAX_VARDS:
        return kluda(f"Klienta vārds nedrīkst būt garāks par {MAX_VARDS} rakstzīmēm.")

    # Rindas
    rindas = dati.get("rindas")
    if not isinstance(rindas, list) or not rindas:
        return kluda("Pasūtījumā jābūt vismaz vienam ēdienam.")

    # P2: viena ēdiena rindas apvieno, saskaitot daudzumu (secība saglabājas)
    apvienots = {}
    for r in rindas:
        if not isinstance(r, dict):
            return kluda("Katrai rindai jābūt objektam ar ediena_id un daudzums.")
        eid, daudz = r.get("ediena_id"), r.get("daudzums")
        if not ir_vesels(eid):
            return kluda("ediena_id jābūt veselam skaitlim.")
        if not ir_vesels(daudz) or not 1 <= daudz <= 10:
            return kluda("Daudzumam jābūt veselam skaitlim no 1 līdz 10.")
        apvienots[eid] = apvienots.get(eid, 0) + daudz

    db = savienojums()
    try:
        saglabajamas = []  # (ediena_id, daudzums, cena_centi)
        for eid, daudz in apvienots.items():
            if daudz > 10:
                return kluda("Viena ēdiena kopējam daudzumam jābūt no 1 līdz 10.")
            e = db.execute(
                "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?", (eid,)
            ).fetchone()
            if e is None:
                return kluda(f"Ēdiens ar numuru {eid} neeksistē.")
            if e["pieejams"] != 1:
                return kluda(f"Ēdiens „{e['nosaukums']}” šobrīd nav pieejams.")
            saglabajamas.append((eid, daudz, e["cena_centi"]))

        # Visas pārbaudes izdevās – saglabā visu kopā vai neko (transakcija)
        with db:
            kursors = db.execute("INSERT INTO pasutijumi (klients) VALUES (?)", (klients,))
            pid = kursors.lastrowid
            db.executemany(
                "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
                "VALUES (?, ?, ?, ?)",
                [(pid, eid, daudz, cena) for eid, daudz, cena in saglabajamas],
            )
        p = pasutijums_json(db, pid)
    finally:
        db.close()

    return jsonify({
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "kopsumma_centi": p["kopsumma_centi"],
    }), 201


@app.get("/api/pasutijumi/<int:pid>")
def skatit_pasutijumu(pid):
    """Viens pasūtījums ar rindām; 404, ja tāda nav."""
    db = savienojums()
    try:
        p = pasutijums_json(db, pid)
    finally:
        db.close()
    if p is None:
        return kluda(f"Pasūtījums Nr. {pid} nav atrasts.", 404)
    return jsonify(p), 200


@app.patch("/api/pasutijumi/<int:pid>")
def mainit_statusu(pid):
    """Maina statusu tikai par vienu soli uz priekšu (P1)."""
    dati = request.get_json(silent=True)
    db = savienojums()
    try:
        p = pasutijums_json(db, pid)
        if p is None:
            return kluda(f"Pasūtījums Nr. {pid} nav atrasts.", 404)
        jauns = dati.get("statuss") if isinstance(dati, dict) else None
        if jauns not in STATUSI:
            return kluda("Statuss var būt tikai: " + ", ".join(STATUSI) + ".")
        tagad = STATUSI.index(p["statuss"])
        if STATUSI.index(jauns) != tagad + 1:
            return kluda(f"Statusu „{p['statuss']}” var mainīt tikai uz nākamo soli.")
        with db:
            db.execute("UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jauns, pid))
        p = pasutijums_json(db, pid)
    finally:
        db.close()
    return jsonify(p), 200


# ---------- Statiskie faili ----------

@app.get("/")
def sakums():
    return send_from_directory(STATIC, "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(STATIC, "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(STATIC, "app.js")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
