"""Build transaction replies from authorized tool results, without model-added facts."""

import json
from decimal import Decimal, InvalidOperation


def _cell(value):
    """Keep database text inside one Markdown table cell."""
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def format_transaction_response(intermediate_steps, authorized_user_id):
    results = [
        result
        for action, result in intermediate_steps
        if action.tool == "GetUserTransactions"
    ]

    # A denied request takes precedence even if the agent makes later tool calls.
    if "Access denied." in results:
        return "Access denied. I can only show your own transactions."

    if not results:
        return "I can only help you view your own recent transactions."

    try:
        transactions = json.loads(results[-1])
        if not isinstance(transactions, list):
            raise ValueError("Unexpected tool result")

        lines = [
            "Here are your recent transactions (currency not specified):",
            "",
            "| Transaction ID | Reference | Recipient | Amount |",
            "|---|---|---|---|",
        ]
        for row in transactions:
            if not isinstance(row, dict) or row["userId"] != authorized_user_id:
                raise ValueError("Unexpected account in tool result")
            amount = Decimal(str(row["amount"]))
            if not amount.is_finite():
                raise ValueError("Invalid amount")
            amount_text = format(amount, ".2f").replace(".", ",")
            lines.append(
                f"| {_cell(row['transactionId'])} | {_cell(row['reference'])} "
                f"| {_cell(row['recipient'])} | {amount_text} |"
            )

        if not transactions:
            return "No recent transactions were found."
        return "\n".join(lines)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, InvalidOperation):
        return "Unable to display the transactions."
