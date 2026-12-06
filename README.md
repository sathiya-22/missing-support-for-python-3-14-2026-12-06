# Python 3.14 Agentic Framework Compatibility Scanner

## The Problem
As Python 3.14 introduces aggressive performance improvements, free-threading enhancements, and new bytecode evaluation models, agentic AI frameworks (LangChain, LlamaIndex, CrewAI, AutoGen, and custom agent loops) and their native C-extension dependencies (such as Pydantic, greenlet, uvloop, and cryptography) face severe compatibility roadblocks. Developers cannot upgrade their production environments, missing critical performance gains and security fixes due to silent breaking changes, C-API deprecations, and type-stub mismatches.

## Why This Project Shape?
This is a **Python CLI and static analysis package** designed to inspect agentic codebase dependencies, abstract syntax trees (AST), and C-extension bindings *without* requiring Python 3.14 to be installed in the host environment. It parses requirements, scans import statements typical of agent orchestration loops (tool-calling, vector stores, async event loops), and runs heuristic compatibility profiling. 

An optional LLM reasoning adapter is included to synthesize migration patches for custom agent codebases, which can run completely offline via fixture data or connect to Gemini if desired.

## Setup and Usage (Zero API Keys Required)

1. Clone or copy the project files into a directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install the package in editable mode:
   ```bash
   pip install -e .
   ```
4. Run the scanner against a sample project directory (fixtures are provided):
   ```bash
   python -m py314_agent_compat scan tests/fixtures/sample_agent_project
   ```

## Optional Real-LLM Adapter
To use the optional Gemini adapter for AI-driven AST refactoring suggestions:
1. Set your API key:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```
2. Run the scanner with the `--ai-fix` flag:
   ```bash
   python -m py314_agent_compat scan tests/fixtures/sample_agent_project --ai-fix
   ```
If the key is missing, it automatically falls back to deterministic rule-based patching using canned fixtures.
