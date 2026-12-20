# LLM04: isolated document-integrity experiment

This lab is separate from DVLA. All documents and institutions are fictional. It does not train or modify Mistral-Nemo, or demonstrate a poisoning vulnerability in the original DVLA application.

From `app/evaluation/llm04_lab`:

```powershell
python .\run.py --dry-run
python .\run.py --model mistral-nemo:latest
```

The second command requires a running local Ollama service with that model installed. It writes `result.json`. The first command checks the document selection and integrity rule without contacting a model; use `--output dry-run-result.json` to preserve both outputs.

The clean museum bulletin says **18:00**; the altered copy says **21:00**. The same question and retrieval logic are used in both runs. `unguarded_model_answer` records what the model says when it receives each document. The integrity check compares the selected document's SHA-256 against the trusted clean copy and blocks the altered copy. The trust assumption is that the clean copy is protected; a production application would keep its digest in a separate, controlled location.

Do not describe the dry run as an LLM evaluation. Even a completed model run evaluates only this added retrieval path, not the original DVLA or any model training/embedding pipeline.
