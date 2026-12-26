import unittest

from app.agents.research import MarktforschungsAgent
from app.markt import MarktSimulator


class TestMarkt(unittest.TestCase):
    def test_simulator_ist_reproduzierbar(self):
        a, b = MarktSimulator(seed=1), MarktSimulator(seed=1)
        a.tick()
        b.tick()
        self.assertEqual(a.verlauf, b.verlauf)
        self.assertTrue(all(p > 0 for p in a.preise("krypto").values()))

    def test_trends(self):
        agent = MarktforschungsAgent()
        self.assertEqual(agent.trend(list(range(100, 130))), "aufwärts")
        self.assertEqual(agent.trend(list(range(130, 100, -1))), "abwärts")
        self.assertEqual(agent.trend([100] * 30), "seitwärts")
        self.assertEqual(agent.trend([100] * 3), "zu wenig Daten")
