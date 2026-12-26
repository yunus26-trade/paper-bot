import json
from datetime import date
from decimal import Decimal

from app import config
from app.engine import OrderAbgelehnt

TAGESSTOPP = "Tagesverlustgrenze erreicht"


class RisikoAgent:
    """Prüft jede Order und stoppt ein Konto bei zu großem Verlust."""

    def __init__(self, depot):
        self.depot = depot
        depot.db.execute(
            "CREATE TABLE IF NOT EXISTS risiko (konto TEXT PRIMARY KEY, stand TEXT)")

    def laden(self, name):
        zeile = self.depot.db.execute(
            "SELECT stand FROM risiko WHERE konto = ?", (name,)).fetchone()
        if zeile:
            return json.loads(zeile[0])
        start = str(config.START_KAPITAL)
        return {"hoch": start, "tag": "", "letzter": start,
                "tagesstart": start, "stopp": None}

    def bewerte(self, name, preise):
        """Berechnet das Vermögen und setzt bei Bedarf den Handelsstopp."""
        konto = self.depot.konten[name]
        if any(symbol not in preise for symbol in konto.positionen):
            raise OrderAbgelehnt("Kursdaten fehlen")
        wert = konto.cash + sum(
            menge * Decimal(str(preise[symbol]))
            for symbol, menge in konto.positionen.items())
        s = self.laden(name)
        heute = date.today().isoformat()
        if s["tag"] != heute:
            s["tag"], s["tagesstart"] = heute, s["letzter"]
            if s["stopp"] == TAGESSTOPP:
                s["stopp"] = None
        hoch = max(Decimal(s["hoch"]), wert)
        if wert <= Decimal(s["tagesstart"]) * (1 - config.MAX_TAGESVERLUST):
            s["stopp"] = s["stopp"] or TAGESSTOPP
        if wert <= hoch * (1 - config.MAX_DRAWDOWN):
            s["stopp"] = "Maximaler Drawdown erreicht"
        s["hoch"], s["letzter"] = str(hoch), str(wert)
        with self.depot.db:
            self.depot.db.execute(
                "REPLACE INTO risiko VALUES (?, ?)", (name, json.dumps(s)))
        return wert, s["stopp"]

    def order(self, name, order_id, seite, symbol, menge, preise):
        """Nur erlaubte Orders werden an das Depot weitergegeben."""
        if symbol not in preise:
            raise OrderAbgelehnt("Kursdaten fehlen")
        wert, stopp = self.bewerte(name, preise)
        if seite == "kauf":
            if stopp:
                raise OrderAbgelehnt("Handelsstopp: " + stopp)
            einsatz = Decimal(str(menge)) * Decimal(str(preise[symbol]))
            if einsatz > wert * config.MAX_RISIKO_PRO_TRADE:
                raise OrderAbgelehnt("Zu viel Risiko für einen Trade")
        self.depot.order(name, order_id, seite, symbol, menge, preise[symbol])
