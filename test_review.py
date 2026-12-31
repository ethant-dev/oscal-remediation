import json
import unittest
from datetime import date
from pathlib import Path

from review import report, review, snapshot_date


class TrackingRules(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path("poam.json").read_text())["plan-of-action-and-milestones"]
        self.items = self.plan["poam-items"]
        self.today = date(2026, 12, 31)

    def test_snapshot(self):
        rows = review(self.plan, self.today)
        self.assertEqual([r[-1] for r in rows], ["Overdue", "Closed", "Closed"])

    def test_due_today_is_not_late(self):
        self.plan["risks"][0]["deadline"] = "2026-12-31T23:59:59Z"
        self.assertEqual(review(self.plan, self.today)[0][-1], "Due within 7 days")

    def test_history_needs_earlier_revision(self):
        with self.assertRaisesRegex(ValueError, "predates"):
            review(self.plan, date(2026, 12, 28))

    def test_snapshot_uses_utc(self):
        self.plan["metadata"]["last-modified"] = "2027-01-01T00:30:00+01:00"
        self.assertEqual(snapshot_date(self.plan), self.today)

    def test_report_uses_verification_only_for_closed_items(self):
        self.items[0]["remarks"] = "Unreviewed working note"
        rows = review(self.plan, self.today)
        text = report(rows, self.today, self.plan)
        self.assertIn(self.items[0]["description"], text)
        self.assertNotIn(self.items[0]["remarks"], text)
        self.assertIn(self.items[1]["remarks"], text)
        self.assertIn("1 open · 1 overdue · 2 closed", text)

    def test_blank_reference(self):
        self.plan["observations"][0]["relevant-evidence"][0]["href"] = "  "
        with self.assertRaisesRegex(ValueError, "source"):
            review(self.plan, self.today)

    def test_missing_owner(self):
        self.items[0]["props"] = []
        with self.assertRaisesRegex(ValueError, "owner"):
            review(self.plan, self.today)

    def test_unverified_closure(self):
        self.items[2].pop("remarks")
        with self.assertRaisesRegex(ValueError, "verification"):
            review(self.plan, self.today)

    def test_broken_reference(self):
        self.plan["observations"].clear()
        with self.assertRaisesRegex(ValueError, "source"):
            review(self.plan, self.today)

    def test_duplicate_risk(self):
        self.items[1]["related-risks"] = self.items[0]["related-risks"]
        with self.assertRaisesRegex(ValueError, "reused"):
            review(self.plan, self.today)
