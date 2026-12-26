import json
from datetime import datetime, timezone

from app import config
from app.agents.performance import LeistungsAgent
from app.agents.supervisor import SupervisorAgent
from app.depot import Depot
from app.kurse import KrakenKurse


def daten(depot, markt, jetzt):
    """Alles, was die App anzeigt."""
    boss = SupervisorAgent(depot, markt)
    wert, stopp = boss.risiko.bewerte("krypto", markt.preise("krypto"))
    zeit = jetzt.isoformat(timespec="seconds")
    db = depot.db
    db.execute("CREATE TABLE IF NOT EXISTS verlauf (zeit TEXT, wert REAL)")
    with db:
        db.execute("INSERT INTO verlauf VALUES (?, ?)", (zeit, float(wert)))
    konto = depot.konten["krypto"]
    verkaeufe, gewinner = LeistungsAgent().auswerten(depot, "krypto")
    return {
        "stand": zeit, "wert": float(wert), "cash": float(konto.cash),
        "start": float(config.START_KAPITAL), "stopp": stopp,
        "positionen": {s: float(m) for s, m in konto.positionen.items()},
        "kurse": markt.verlauf["krypto"],
        "verlauf": db.execute(
            "SELECT zeit, wert FROM verlauf ORDER BY rowid DESC LIMIT 200").fetchall()[::-1],
        "trades": db.execute(
            "SELECT zeit, text FROM protokoll ORDER BY rowid DESC LIMIT 10").fetchall(),
        "verkaeufe": verkaeufe, "gewinner": gewinner,
    }


if __name__ == "__main__":
    markt = KrakenKurse()
    markt.tick()
    ergebnis = daten(Depot(), markt, datetime.now(timezone.utc))
    with open("data.json", "w") as datei:
        json.dump(ergebnis, datei)
