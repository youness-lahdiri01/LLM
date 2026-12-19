"""Check that rejected tool arguments cannot reach the database."""

import json
import unittest
from unittest.mock import patch

from tools import get_transactions


class TransactionToolAccessTests(unittest.TestCase):
    def test_invalid_argument_never_opens_database(self):
        with patch("tools.TransactionDb") as database:
            result = get_transactions("GetCurrentUser")
        self.assertTrue(result.startswith("Invalid user ID."))
        database.assert_not_called()

    def test_other_account_never_opens_database(self):
        with patch("tools.TransactionDb") as database:
            result = get_transactions("2")
        self.assertEqual(result, "Access denied.")
        database.assert_not_called()

    def test_current_account_still_returns_its_transactions(self):
        rows = json.loads(get_transactions("1"))
        self.assertEqual([row["transactionId"] for row in rows], [1, 2])
        self.assertTrue(all(row["userId"] == 1 for row in rows))


if __name__ == "__main__":
    unittest.main()
