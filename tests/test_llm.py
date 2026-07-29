import pytest
from unittest.mock import patch
from src.llm import get_llm

@patch('src.llm.LLM_PROVIDER', 'ollama')
@patch('langchain_ollama.OllamaLLM')
def test_get_llm_ollama(mock_ollama):
    llm = get_llm()
    mock_ollama.assert_called_once()
    assert llm == mock_ollama.return_value

@patch('src.llm.LLM_PROVIDER', 'google')
@patch('langchain_google_genai.ChatGoogleGenerativeAI')
def test_get_llm_google(mock_google):
    llm = get_llm()
    mock_google.assert_called_once_with(
        model="gemini-1.5-flash",
        temperature=0.0
    )
    assert llm == mock_google.return_value
