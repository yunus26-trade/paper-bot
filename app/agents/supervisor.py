from uuid import uuid4

from app.agents.execution import AusfuehrungsAgent
from app.agents.research import MarktforschungsAgent
from app.agents.risk import RisikoAgent
from app.agents.strategy import StrategieAgent


class SupervisorAgent:
    """Koordiniert alle Agenten für die drei Konten."""

    def __init__(self, depot, markt):
        self.depot, self.markt = depot, markt
        self.research = MarktforschungsAgent()
        self.strategie = StrategieAgent()
        self.risiko = RisikoAgent(depot)
        self.ausfuehrung = AusfuehrungsAgent(self.risiko)
        self.lauf, self.nr = uuid4().hex[:8], 0
        depot.db.execute(
            "CREATE TABLE IF NOT EXISTS protokoll (konto TEXT, text TEXT,"
            " zeit TEXT DEFAULT CURRENT_TIMESTAMP)")

    def einstand(self, konto, symbol):
        zeile = self.depot.db.execute(
            "SELECT preis FROM trades WHERE konto = ? AND symbol = ?"
            " AND seite = 'kauf' ORDER BY rowid DESC LIMIT 1",
            (konto, symbol)).fetchone()
        return float(zeile[0]) if zeile else 0

    def schritt(self):
        self.markt.tick()
        self.nr += 1
        for konto, symbole in self.markt.verlauf.items():
            preise = self.markt.preise(konto)
            self.risiko.bewerte(konto, preise)
            for symbol, kurse in symbole.items():
                seite = self.strategie.entscheide(
                    self.research.trend(kurse),
                    self.depot.konten[konto].positionen.get(symbol),
                    kurse[-1], self.einstand(konto, symbol))
                if seite:
                    order_id = f"{self.lauf}-{self.nr}-{symbol}-{seite}"
                    text = self.ausfuehrung.ausfuehren(
                        konto, order_id, seite, symbol, preise)
                    with self.depot.db:
                        self.depot.db.execute(
                            "INSERT INTO protokoll (konto, text) VALUES (?, ?)",
                            (konto, text))
