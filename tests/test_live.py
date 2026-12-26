import unittest
from datetime import datetime, timezone

from app.depot import Depot
from app.kurse import KrakenKurse
from app.live import lauf


def falsch(paar):
    kerzen = [[i, "0", "0", "0", str(100 + i)] for i in range(30)]
    return {"error": [], "result": {paar: kerzen, "last": 0}}


class TestLive(unittest.TestCase):
    def test_meldet_kauf_und_einen_tagesbericht(self):
        depot = Depot(":memory:")
        self.addCleanup(depot.db.close)
        post = []
        morgens = datetime(2027, 1, 1, 8, tzinfo=timezone.utc)
        abends = datetime(2027, 1, 1, 18, tzinfo=timezone.utc)
        for zeit in (morgens, morgens, abends, abends):
            lauf(depot, KrakenKurse(abruf=falsch), lambda t, x: post.append(t), zeit)
        self.assertEqual(len(post), 2)
