import unittest

from app.agents.risk import RisikoAgent
from app.depot import Depot
from app.engine import OrderAbgelehnt


class TestRisiko(unittest.TestCase):
    def setUp(self):
        self.depot = Depot(":memory:")
        self.addCleanup(self.depot.db.close)
        self.agent = RisikoAgent(self.depot)

    def order(self, order_id, seite, menge, preis):
        self.agent.order("aktien", order_id, seite, "TEST", menge, {"TEST": preis})

    def test_max_risiko_pro_trade(self):
        with self.assertRaises(OrderAbgelehnt):
            self.order("1", "kauf", 34, 100)
        self.order("2", "kauf", 33, 100)

    def test_handelsstopp_bei_verlust(self):
        for i in range(6):
            self.order(str(i), "kauf", 33, 100)
        self.assertIsNotNone(self.agent.bewerte("aktien", {"TEST": 80})[1])
        with self.assertRaises(OrderAbgelehnt):
            self.order("7", "kauf", 1, 80)
        self.order("8", "verkauf", 1, 80)
        neu = RisikoAgent(self.depot)
        self.assertIsNotNone(neu.bewerte("aktien", {"TEST": 100})[1])
