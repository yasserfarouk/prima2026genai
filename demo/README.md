# PRIMA 2026 tutorial demo: LLM negotiators with negmas-llm and HANI2

```bash
uv venv -p 3.13 && uv pip install "negmas-llm[mcp] @ git+https://github.com/autoneg/negmas-llm" "hani2 @ git+https://github.com/autoneg/hani2"
# (PyPI negmas-llm 0.4.3 lacks pablove, judging and MCP; use GitHub main until the next release)
export OLLAMA_API_KEY=...                 # Ollama Cloud; models default to gemma4:31b (override with DEMO_MODEL)
export LITELLM_LOCAL_MODEL_COST_MAP=True  # avoids litellm fetching its cost map at import
python run_demo.py                        # the four modes against a classical buyer; writes out_<Name>.json
python run_demo.py --judge PureLLM        # also scores the seller's messages with the LLM judge
hani2 --opponents file:negotiators.TalkingBoulware --no-assistant --page play   # play it at http://localhost:5006
```

- `negotiators.py`: `PureLLM` (mode 1), `TalkingBoulware` (mode 2), `ToolUsingLLM` (mode 3), `Narrator` (PABLO-ve).
- Mode 4 is the `negmas-mcp` server (`negmas-mcp --transport streamable-http --port 8000`).
- `judge_saved.py` judges a saved text transcript (used for the qwen3:4b leakage example).
- The `out_*` files are the real runs that the slides quote (one run each).
