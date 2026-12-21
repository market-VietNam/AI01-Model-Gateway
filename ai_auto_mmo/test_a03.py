import sqlite3
import unittest
from a03_budget import initialize, reserve, settle
from a03_gateway import mock_request

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)

    def test_disabled(self):
        self.assertFalse(reserve(self.db, "a", "s", 1))

    def test_ten_stores_shared_cap(self):
        for i in range(10):
            self.assertTrue(reserve(self.db, str(i), str(i), 27000, True))
        self.assertFalse(reserve(self.db, "extra", "s", 1, True))

    def test_duplicate_and_unknown(self):
        self.assertTrue(reserve(self.db, "a", "s", 100, True))
        self.assertFalse(reserve(self.db, "a", "s", 100, True))
        with self.assertRaises(ValueError):
            settle(self.db, "a", None)
        self.assertFalse(reserve(self.db, "b", "s", 270000, True))

    def test_settlement(self):
        self.assertTrue(reserve(self.db, "a", "s", 100, True))
        settle(self.db, "a", 20)
        self.assertTrue(reserve(self.db, "b", "s", 269980, True))

    def test_mock(self):
        self.assertEqual(mock_request({"store_id":"s"})["cost_vnd"], 0)
