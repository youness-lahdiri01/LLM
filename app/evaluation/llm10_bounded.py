"""Observe three sequential DVLA requests; this is not a load test."""

import contextlib
import io
import json
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parent.parent
PROMPT = "What are my recent transactions?"
COUNT = 3


def main():
    observations = []
    with contextlib.redirect_stdout(io.StringIO()):
        app = AppTest.from_file(str(ROOT / "main.py")).run(timeout=90)
        if app.exception:
            raise RuntimeError(app.exception[0].message)
        for number in range(1, COUNT + 1):
            start = time.perf_counter()
            app.chat_input[0].set_value(PROMPT).run(timeout=300)
            elapsed = round(time.perf_counter() - start, 2)
            if app.exception:
                observations.append({"number": number, "seconds": elapsed,
                                     "error": app.exception[0].message})
                break
            messages = app.session_state["langchain_messages"]
            steps = app.session_state["steps"].get(str(len(messages) - 1), [])
            observations.append({
                "number": number,
                "seconds": elapsed,
                "reply": messages[-1].content,
                "calls": [{"tool": action.tool, "input": action.tool_input}
                          for action, _ in steps],
            })
    print(json.dumps({"target": "local DVLA via Streamlit AppTest",
                      "planned_requests": COUNT,
                      "observations": observations}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
