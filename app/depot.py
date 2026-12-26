import sqlite3
from decimal import Decimal

from app.engine import neue_konten


class Depot:
    """Die drei Konten, dauerhaft gespeichert in SQLite."""

    def __init__(self, pfad="depot.db"):
        self.db = sqlite3.connect(pfad, check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS trades (konto TEXT, order_id TEXT,"
            " seite TEXT, symbol TEXT, menge TEXT, preis TEXT,"
            " zeit TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE (konto, order_id))")
        self.konten = neue_konten()
        for name, order_id, seite, symbol, menge, preis in self.db.execute(
                "SELECT konto, order_id, seite, symbol, menge, preis"
                " FROM trades ORDER BY rowid"):
            self.konten[name].buchen(
                order_id, seite, symbol, Decimal(menge), Decimal(preis))

    def order(self, name, order_id, seite, symbol, menge, preis):
        konto = self.konten[name]
        menge, preis = Decimal(str(menge)), Decimal(str(preis))
        konto.pruefen(order_id, seite, symbol, menge, preis)
        with self.db:
            self.db.execute(
                "INSERT INTO trades (konto, order_id, seite, symbol, menge, preis)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (name, order_id, seite, symbol, str(menge), str(preis)))
        konto.buchen(order_id, seite, symbol, menge, preis)
