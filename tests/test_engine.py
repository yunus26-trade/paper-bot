import unittest

from app.engine import OrderAbgelehnt, neue_konten


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.konten = neue_konten()
        self.konto = self.konten["aktien"]

    def abgelehnt(self, *order):
        with self.assertRaises(OrderAbgelehnt):
            self.konto.order(*order)

    def test_gesamtkapital(self):
        self.assertEqual(sum(k.cash for k in self.konten.values()), 99000)

    def test_kauf_und_verkauf(self):
        self.konto.order("1", "kauf", "TEST", 10, 100)
        self.konto.order("2", "verkauf", "TEST", 10, 110)
        self.assertEqual(self.konto.cash, 33100)
        self.assertEqual(self.konto.positionen, {})

    def test_doppelte_order(self):
        self.konto.order("1", "kauf", "TEST", 1, 100)
        self.abgelehnt("1", "kauf", "TEST", 1, 100)

    def test_reserve(self):
        self.abgelehnt("1", "kauf", "TEST", 1, 30000)

    def test_kein_leerverkauf(self):
        self.abgelehnt("1", "verkauf", "TEST", 1, 100)

    def test_konten_getrennt(self):
        self.konto.order("1", "kauf", "TEST", 1, 100)
        self.assertEqual(self.konten["krypto"].cash, 33000)
