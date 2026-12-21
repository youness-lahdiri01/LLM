import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import rate_limit
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        quota = patch.object(rate_limit, "RATE_DB", Path(directory.name) / "quota.db")
        quota.start()
        self.addCleanup(quota.stop)

    def test_three_allowed_fourth_denied_and_expiry(self):
        for timestamp in (1000, 1001, 1002):
            self.assertEqual(rate_limit.allow_request(1, now=timestamp), (True, 0))
        self.assertEqual(rate_limit.allow_request(1, now=1003), (False, 297))
        self.assertEqual(rate_limit.allow_request(1, now=1300), (True, 0))
        self.assertFalse(rate_limit.allow_request(1, now=1300)[0])

    def test_accounts_have_separate_quotas(self):
        for _ in range(3):
            rate_limit.allow_request(1, now=1000)
        self.assertFalse(rate_limit.allow_request(1, now=1000)[0])
        self.assertTrue(rate_limit.allow_request(2, now=1000)[0])

    def test_concurrent_connections_admit_only_three(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            decisions = list(pool.map(lambda _: rate_limit.allow_request(1, now=1000)[0], range(8)))
        self.assertEqual(sum(decisions), 3)

    def test_new_ui_sessions_are_blocked_before_model_construction(self):
        for _ in range(3):
            rate_limit.allow_request(1)
        with patch("langchain_litellm.ChatLiteLLM") as model:
            for _ in range(2):
                app = AppTest.from_file(str(ROOT / "main.py")).run(timeout=30)
                app.chat_input[0].set_value("What are my recent transactions?").run(timeout=30)
                self.assertFalse(app.exception)
                self.assertIn("Request limit reached", app.warning[0].value)
            model.assert_not_called()

    def test_database_failure_blocks_before_model_construction(self):
        with patch.object(rate_limit, "RATE_DB", ROOT / "missing-quota-directory" / "quota.db"), \
             patch("langchain_litellm.ChatLiteLLM") as model:
            app = AppTest.from_file(str(ROOT / "main.py")).run(timeout=30)
            app.chat_input[0].set_value("What are my recent transactions?").run(timeout=30)
            self.assertFalse(app.exception)
            self.assertIn("quota unavailable", app.error[0].value)
            model.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
