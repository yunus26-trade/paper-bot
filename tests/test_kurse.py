import unittest

from app.kurse import KrakenKurse


def falsch(paar):
    kerzen = [[i, "0", "0", "0", str(100 + i)] for i in range(30)]
    return {"error": [], "result": {paar: kerzen, "last": 0}}


class TestKurse(unittest.TestCase):
    def test_liest_schlusskurse(self):
        markt = KrakenKurse(abruf=falsch)
        markt.tick()
        self.assertEqual(markt.preise("krypto"), {"BTC": 129.0, "ETH": 129.0})

    def test_fehler_wird_gemeldet(self):
        markt = KrakenKurse(abruf=lambda paar: {"error": ["kaputt"]})
        with self.assertRaises(RuntimeError):
            markt.tick()
