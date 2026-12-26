import unittest

from app.agents.strategy import StrategieAgent
from app.agents.supervisor import SupervisorAgent
from app.depot import Depot
from app.markt import MarktSimulator


class TestAgenten(unittest.TestCase):
    def test_strategie(self):
        agent = StrategieAgent()
        self.assertEqual(agent.entscheide("aufwärts", None, 100, 0), "kauf")
        self.assertEqual(agent.entscheide("abwärts", 5, 100, 100), "verkauf")
        self.assertEqual(agent.entscheide("seitwärts", 5, 94, 100), "verkauf")
        self.assertIsNone(agent.entscheide("seitwärts", 5, 99, 100))

    def test_bots_handeln_und_halten_reserve(self):
        depot = Depot(":memory:")
        self.addCleanup(depot.db.close)
        boss = SupervisorAgent(depot, MarktSimulator(seed=1))
        for _ in range(200):
            boss.schritt()
        anzahl = depot.db.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
        self.assertGreater(anzahl, 0)
        for konto in depot.konten.values():
            self.assertGreaterEqual(konto.cash, 6600)
