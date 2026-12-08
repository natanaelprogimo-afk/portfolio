import sqlite3
import unittest
from pathlib import Path

BASE = Path(__file__).parent


def statements(path):
    """Split a .sql file into complete statements, dropping comment-only lines."""
    found, buffer = [], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if not buffer and (not line.strip() or line.lstrip().startswith("--")):
            continue
        buffer += line + "\n"
        if sqlite3.complete_statement(buffer):
            found.append(buffer.strip())
            buffer = ""
    return found


class TestSQL(unittest.TestCase):
    """The tests execute the exact statements published in queries.sql."""

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((BASE / "schema-and-seed.sql").read_text(encoding="utf-8"))
        self.paid, self.latest, self.plan = statements(BASE / "queries.sql")

    def test_file_has_the_three_documented_statements(self):
        self.assertTrue(self.paid.startswith("SELECT c.customer_id"))
        self.assertTrue(self.latest.startswith("WITH ranked"))
        self.assertTrue(self.plan.startswith("EXPLAIN QUERY PLAN"))

    def test_paid_total_per_customer_excludes_refunded_and_pending(self):
        rows = self.db.execute(self.paid).fetchall()
        self.assertEqual(rows, [(1, "Sample A", 1, 2999), (2, "Sample B", 1, 1500)])

    def test_latest_event_is_reported_for_every_order(self):
        rows = self.db.execute(self.latest).fetchall()
        self.assertEqual(rows, [
            (101, "paid", "paid"),
            (102, "refunded", "refunded"),
            (103, "paid", "paid"),
            (104, "pending", "created"),
        ])

    def test_recent_orders_lookup_uses_the_composite_index(self):
        details = " ".join(row[3] for row in self.db.execute(self.plan))
        self.assertIn("idx_orders_customer_recent", details)

    def test_schema_indexes(self):
        indexes = {row[1] for row in self.db.execute("PRAGMA index_list('orders')")}
        self.assertIn("idx_orders_customer_recent", indexes)
        self.assertIn("idx_orders_status_recent", indexes)


if __name__ == "__main__":
    unittest.main()
