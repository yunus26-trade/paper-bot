from decimal import Decimal


class LeistungsAgent:
    """Zählt Verkäufe und wie viele davon Gewinn gebracht haben."""

    def auswerten(self, depot, konto):
        einstand, verkaeufe, gewinner = {}, 0, 0
        for seite, symbol, preis in depot.db.execute(
                "SELECT seite, symbol, preis FROM trades WHERE konto = ? ORDER BY rowid",
                (konto,)):
            if seite == "kauf":
                einstand[symbol] = Decimal(preis)
            else:
                verkaeufe += 1
                gewinner += Decimal(preis) > einstand[symbol]
        return verkaeufe, gewinner
