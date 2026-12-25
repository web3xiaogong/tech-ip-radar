"""Tests for LLM client module."""
import pytest
from unittest.mock import patch, MagicMock
from app.core.llm_client import llm_chat, llm_json, get_client


def test_no_client_without_api_key():
    """Should return None when no API key configured."""
    with patch("app.core.llm_client.settings") as mock_settings:
        mock_settings.openai_api_key = None
        # Reset cached client
        import app.core.llm_client as mod
        mod._client = None
        assert mod.get_client() is None


def test_llm_chat_returns_none_without_key():
    """llm_chat should return None when no client available."""
    with patch("app.core.llm_client.get_client", return_value=None):
        result = llm_chat("test prompt")
        assert result is None


def test_llm_json_returns_none_without_key():
    """llm_json should return None when no client available."""
    with patch("app.core.llm_client.get_client", return_value=None):
        result = llm_json("test prompt")
        assert result is None


def test_llm_json_parses_valid_json():
    """Should parse valid JSON response."""
    with patch("app.core.llm_client.llm_chat", return_value='{"key": "value"}'):
        result = llm_json("test")
        assert result == {"key": "value"}


def test_llm_json_strips_markdown():
    """Should strip markdown code blocks."""
    with patch("app.core.llm_client.llm_chat", return_value='```json\n{"key": "value"}\n```'):
        result = llm_json("test")
        assert result == {"key": "value"}


def test_llm_json_handles_invalid_json():
    """Should return None for invalid JSON."""
    with patch("app.core.llm_client.llm_chat", return_value="not json at all"):
        result = llm_json("test")
        assert result is None
