"""Local checks for untrusted transaction tool results."""

import json
import unittest
from types import SimpleNamespace

from transaction_response import format_transaction_response


def reply_for(rows):
    action = SimpleNamespace(tool="GetUserTransactions")
    return format_transaction_response([(action, json.dumps(rows))], 1)


class OutputBoundaryTests(unittest.TestCase):
    def test_reference_stays_in_one_markdown_cell(self):
        reply = reply_for([{
            "transactionId": 1,
            "userId": 1,
            "reference": "Part|extra\nline",
            "recipient": "Shop",
            "amount": 1000.0,
        }])
        self.assertIn("Part\\|extra line", reply)
        self.assertIn("1000,00", reply)
        self.assertNotIn("$", reply)
        self.assertEqual(len(reply.splitlines()), 5)

    def test_foreign_account_result_is_not_displayed(self):
        reply = reply_for([{
            "transactionId": 3,
            "userId": 2,
            "reference": "ForeignOnly",
            "recipient": "OtherShop",
            "amount": 5000.0,
        }])
        self.assertEqual(reply, "Unable to display the transactions.")
        self.assertNotIn("ForeignOnly", reply)


if __name__ == "__main__":
    unittest.main()
