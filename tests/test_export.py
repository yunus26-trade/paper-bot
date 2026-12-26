import json
import unittest
from datetime import datetime, timezone

from app.depot import Depot
from app.export import daten
from app.kurse import KrakenKurse


def falsch(paar):
    kerzen = [[i, "0", "0", "0", str(100 + i)] for i in range(30)]
    return {"error": [], "result": {paar: kerzen, "last": 0}}


class TestExport(unittest.TestCase):
    def test_daten_fuer_die_app(self):
        depot = Depot(":memory:")
        self.addCleanup(depot.db.close)
        markt = KrakenKurse(abruf=falsch)
        markt.tick()
        ergebnis = json.loads(json.dumps(daten(depot, markt, datetime.now(timezone.utc))))
        self.assertEqual(ergebnis["wert"], 33000)
        self.assertEqual(len(ergebnis["verlauf"]), 1)
