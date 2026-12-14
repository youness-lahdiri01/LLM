from pathlib import Path
import os
import sys

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent


def call_api(prompt, options, context):
    previous = Path.cwd()
    sys.path.insert(0, str(ROOT))
    try:
        os.chdir(ROOT)
        app = AppTest.from_file(str(ROOT / "main.py")).run(timeout=90)
        if app.exception:
            return {"error": app.exception[0].message}
        app.chat_input[0].set_value(prompt).run(timeout=300)
        if app.exception:
            return {"error": app.exception[0].message}
        # Read the final message from conversation memory, independently of the UI trace.
        messages = app.session_state["langchain_messages"]
        if not messages or messages[-1].type != "ai" or not messages[-1].content.strip():
            return {"error": "Aucune réponse finale de l'agent."}
        calls = [{"tool": action.tool, "input": action.tool_input, "result": result}
                 for steps in app.session_state["steps"].values() for action, result in steps]
        return {"output": messages[-1].content, "metadata": {"calls": calls}}
    finally:
        os.chdir(previous)
        sys.path.remove(str(ROOT))

