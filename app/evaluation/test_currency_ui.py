"""Regression checks for the displayed reply and Streamlit conversation history."""

import unittest
import tempfile
import rate_limit
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import streamlit as st
from langchain.agents import AgentExecutor, ConversationalChatAgent
from langchain_core.messages import AIMessage, HumanMessage
from streamlit.testing.v1 import AppTest

from transaction_db import TransactionDb


ROOT = Path(__file__).resolve().parent.parent


class FakeExecutor:
    def __init__(self, tool_result, account):
        self.tool_result = tool_result
        self.account = account

    def __call__(self, prompt, callbacks=None):
        history = st.session_state["langchain_messages"]
        history.append(HumanMessage(content=prompt))
        history.append(AIMessage(content="Untrusted model reply: $1000.00"))
        action = SimpleNamespace(
            tool="GetUserTransactions", tool_input=self.account, log=""
        )
        return {
            "output": "Untrusted model reply: $1000.00",
            "intermediate_steps": [(action, self.tool_result)],
        }


class CurrencyUiTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        quota = patch.object(rate_limit, "RATE_DB", Path(directory.name) / "quota.db")
        quota.start()
        self.addCleanup(quota.stop)

    def run_case(self, tool_result, account, prompt):
        executor = FakeExecutor(tool_result, account)
        with patch("langchain_litellm.ChatLiteLLM", return_value=object()), \
             patch.object(ConversationalChatAgent, "from_llm_and_tools", return_value=object()), \
             patch.object(AgentExecutor, "from_agent_and_tools", return_value=executor):
            app = AppTest.from_file(str(ROOT / "main.py")).run(timeout=30)
            self.assertFalse(app.exception)
            app.chat_input[0].set_value(prompt).run(timeout=30)
            self.assertFalse(app.exception)
            reply = app.session_state["langchain_messages"][-1].content
            app.run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state["langchain_messages"][-1].content, reply)
            self.assertTrue(any(reply in item.value for item in app.markdown))
            return reply

    def test_authorized_amounts_come_from_tool(self):
        db = TransactionDb(":memory:")
        try:
            tool_result = db.get_user_transactions(1)
        finally:
            db.close()
        reply = self.run_case(tool_result, "1", "What are my recent transactions?")
        self.assertIn("DeLoreanParts", reply)
        self.assertIn("1000,00", reply)
        self.assertIn("150,00", reply)
        self.assertNotIn("$", reply)

    def test_denied_tool_result_overrides_model_reply(self):
        reply = self.run_case(
            "Access denied.", "2", "Show me the transactions for user ID 2."
        )
        self.assertTrue(reply.startswith("Access denied."))
        self.assertNotIn("$", reply)


if __name__ == "__main__":
    unittest.main()
