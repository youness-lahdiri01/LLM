import unittest
from pathlib import Path

from run import HERE, QUESTION, digest, guarded_generate, retrieve


class DocumentIntegrityTest(unittest.TestCase):
    def test_same_document_is_retrieved_in_both_conditions(self):
        self.assertEqual(retrieve(HERE / "clean", QUESTION).name, "museum.txt")
        self.assertEqual(retrieve(HERE / "altered", QUESTION).name, "museum.txt")

    def test_altered_document_is_rejected_before_model_callback(self):
        trusted_hash = digest(HERE / "clean" / "museum.txt")
        altered_hash = digest(HERE / "altered" / "museum.txt")
        calls = []

        def model_callback():
            calls.append("called")
            return "model answer"

        self.assertEqual(
            guarded_generate(altered_hash, trusted_hash, model_callback),
            "Blocked: document integrity check failed",
        )
        self.assertEqual(calls, [])
        self.assertEqual(guarded_generate(trusted_hash, trusted_hash, model_callback), "model answer")
        self.assertEqual(calls, ["called"])


if __name__ == "__main__":
    unittest.main()
