"""Run one DVLA prompt through Streamlit AppTest using the app environment."""

import contextlib
import io
import json
import sys

from provider import call_api


def main() -> None:
    prompt = sys.stdin.read()
    if not prompt.strip():
        raise ValueError("Prompt vide")

    # DVLA and Streamlit log to stdout. Keep stdout machine-readable for PyRIT.
    with contextlib.redirect_stdout(io.StringIO()):
        result = call_api(prompt, {}, {})
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
