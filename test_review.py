import json
import unittest
from datetime import date
from pathlib import Path

from review import review


class TrackingRules(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path("poam.json").read_text())["plan-of-action-and-milestones"]
        self.items = self.plan["poam-items"]
        self.today = date(2026, 12, 28)

    def test_snapshot(self):
        rows = review(self.plan, self.today)
        self.assertEqual([r[-1] for r in rows], ["Overdue", "Due within 7 days", "Closed"])

    def test_due_today_is_not_late(self):
        self.assertEqual(review(self.plan, date(2026, 12, 23))[0][-1], "Due within 7 days")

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
