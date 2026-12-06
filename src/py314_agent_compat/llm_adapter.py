import os
import json
from abc import ABC, abstractmethod

class BaseLLMAdapter(ABC):
    @abstractmethod
    def generate_migration_patch(self, issue_summary: str) -> str:
        """Accepts an issue summary and returns a structured migration suggestion."""
        pass

class OfflineFixtureAdapter(BaseLLMAdapter):
    def __init__(self, fixture_path: str = None):
        self.fixture_data = {
            "greenlet": "CRITICAL: Replace direct greenlet usage with standard asyncio tasks or update to greenlet>=3.1.1 which patches PyEval_EvalFrameEx equivalents.",
            "ast.Str": "REFACTOR: Change ast.Str(s=...) to ast.Constant(value=...) to comply with Python 3.14 AST node cleanups.",
            "default": "REVIEW: Check C-extension setup.py/pyproject.toml for explicit Python 3.14 classifier and test against latest pre-releases."
        }

    def generate_migration_patch(self, issue_summary: str) -> str:
        for key, patch in self.fixture_data.items():
            if key.lower() in issue_summary.lower():
                return patch
        return self.fixture_data["default"]

class GeminiAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str):
        self.api_key = api_key
        # Lazy import to avoid hard dependency when offline
        try:
            import google.genai as genai
            self.client = genai.Client(api_key=self.api_key)
        except ImportError:
            raise RuntimeError("google-genai package is required for GeminiAdapter.")

    def generate_migration_patch(self, issue_summary: str) -> str:
        prompt = f"""
        You are an expert Python core developer and agentic framework maintainer.
        An automated scanner found the following Python 3.14 compatibility issue in an agent codebase:
        
        {issue_summary}
        
        Provide a concise, highly technical code migration fix or configuration update to resolve this for Python 3.14.
        """
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
