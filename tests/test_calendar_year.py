# SPDX-License-Identifier: Apache-2.0
"""issued_at year range in the calendar check: 0000 is rejected, 0001 and 9999 are accepted (format check only)."""
import json, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.receipt_r6 import check_receipt_format

R = json.load(open(os.path.join(HERE, "vectors", "r6_draft_receipt.json")))
CAL = "issued_at is not a real calendar date and time"


def errs(issued_at):
    r = dict(R)
    r["issued_at"] = issued_at
    return check_receipt_format(r, experimental=True)


class CalendarYear(unittest.TestCase):
    def test_year_0000_rejected(self):
        self.assertIn(CAL, errs("0000-01-01T00:00:00Z"))
        self.assertIn(CAL, errs("0000-02-29T12:00:00.5Z"))

    def test_year_0001_accepted(self):
        self.assertNotIn(CAL, errs("0001-01-01T00:00:00Z"))

    def test_year_9999_accepted(self):
        self.assertNotIn(CAL, errs("9999-12-31T23:59:60Z"))

    def test_original_receipt_unchanged(self):
        self.assertEqual(check_receipt_format(dict(R), experimental=True), [])


if __name__ == "__main__":
    unittest.main()
