import unittest

from app import main


class TestDashboard(unittest.TestCase):
    def test_start_stopp_und_status(self):
        main.start()
        self.assertTrue(main.status()["laeuft"])
        main.stopp()
        daten = main.status()
        self.assertFalse(daten["laeuft"])
        self.assertEqual(len(daten["konten"]), 3)
