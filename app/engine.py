from decimal import Decimal

from app import config


class OrderAbgelehnt(Exception):
    pass


class Konto:
    """Ein virtuelles Paper-Trading-Konto."""

    def __init__(self):
        self.cash = config.START_KAPITAL
        self.positionen = {}  # Symbol -> Menge
        self.order_ids = set()

    def pruefen(self, order_id, seite, symbol, menge, preis):
        if order_id in self.order_ids:
            raise OrderAbgelehnt("Doppelte Order")
        if menge <= 0 or preis <= 0:
            raise OrderAbgelehnt("Menge und Preis müssen positiv sein")
        if seite == "kauf":
            reserve = config.START_KAPITAL * config.MIN_KAPITALRESERVE
            if self.cash - menge * preis < reserve:
                raise OrderAbgelehnt("Kapitalreserve würde unterschritten")
        elif seite == "verkauf":
            if menge > self.positionen.get(symbol, 0):
                raise OrderAbgelehnt("Nicht genug Bestand")
        else:
            raise OrderAbgelehnt("Unbekannte Order-Art")

    def buchen(self, order_id, seite, symbol, menge, preis):
        vorzeichen = 1 if seite == "kauf" else -1
        self.cash -= vorzeichen * menge * preis
        bestand = self.positionen.get(symbol, 0) + vorzeichen * menge
        if bestand:
            self.positionen[symbol] = bestand
        else:
            self.positionen.pop(symbol, None)
        self.order_ids.add(order_id)

    def order(self, order_id, seite, symbol, menge, preis):
        menge, preis = Decimal(str(menge)), Decimal(str(preis))
        self.pruefen(order_id, seite, symbol, menge, preis)
        self.buchen(order_id, seite, symbol, menge, preis)


def neue_konten():
    return {name: Konto() for name in config.KONTEN}
