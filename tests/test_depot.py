import os
import tempfile
import unittest

from app.depot import Depot
from app.engine import OrderAbgelehnt


class TestDepot(unittest.TestCase):
    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.pfad = os.path.join(ordner.name, "test.db")

    def oeffnen(self):
        depot = Depot(self.pfad)
        self.addCleanup(depot.db.close)
        return depot

    def test_trade_bleibt_nach_neustart(self):
        self.oeffnen().order("krypto", "1", "kauf", "BTC", "0.1", 50000)
        neu = self.oeffnen()
        self.assertEqual(neu.konten["krypto"].cash, 28000)
        with self.assertRaises(OrderAbgelehnt):
            neu.order("krypto", "1", "kauf", "BTC", "0.1", 50000)

    def test_abgelehnte_order_wird_nicht_gespeichert(self):
        with self.assertRaises(OrderAbgelehnt):
            self.oeffnen().order("aktien", "1", "verkauf", "TEST", 1, 100)
        self.assertEqual(self.oeffnen().konten["aktien"].cash, 33000)
