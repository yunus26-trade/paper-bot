from datetime import datetime, timezone

from app import config
from app.agents.supervisor import SupervisorAgent
from app.depot import Depot
from app.kurse import KrakenKurse
from app.melden import sende


def lauf(depot, markt, senden=sende, jetzt=None):
    jetzt = jetzt or datetime.now(timezone.utc)
    boss = SupervisorAgent(depot, markt)
    depot.db.execute("CREATE TABLE IF NOT EXISTS meldung (tag TEXT)")
    letzte = depot.db.execute(
        "SELECT COALESCE(MAX(rowid), 0) FROM protokoll").fetchone()[0]
    boss.schritt()
    neu = [text for (text,) in depot.db.execute(
        "SELECT text FROM protokoll WHERE rowid > ?", (letzte,))
        if not text.startswith("abgelehnt")]
    wert, stopp = boss.risiko.bewerte("krypto", markt.preise("krypto"))
    plus = wert - config.START_KAPITAL
    titel = f"{'Plus' if plus >= 0 else 'Verlust'}: {plus:+.2f} €"
    zeilen = [f"Krypto-Konto {wert:.2f} € ({plus / config.START_KAPITAL * 100:+.2f} %)"]
    zeilen += neu
    zeilen += [f"hält {menge} {s}" for s, menge in depot.konten["krypto"].positionen.items()]
    if stopp:
        zeilen.append("STOPP: " + stopp)
    heute = jetzt.date().isoformat()
    # Tagesbericht: erster Lauf ab 18 Uhr UTC (19 Uhr deutsche Winterzeit)
    taeglich = jetzt.hour >= 18 and not depot.db.execute(
        "SELECT 1 FROM meldung WHERE tag = ?", (heute,)).fetchone()
    if neu or taeglich:
        senden(titel, "\n".join(zeilen))
    if taeglich:
        with depot.db:
            depot.db.execute("INSERT INTO meldung VALUES (?)", (heute,))
    return titel, zeilen


if __name__ == "__main__":
    markt = KrakenKurse()
    titel, zeilen = lauf(Depot(), markt)
    for symbol, kurse in markt.verlauf["krypto"].items():
        print(f"{symbol} {kurse[-1]:.2f} €")
    print(titel, *zeilen, sep="\n")
