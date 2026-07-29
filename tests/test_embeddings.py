import pytest
from unittest.mock import patch
from src.embeddings import get_embeddings

@patch('src.embeddings.EMBED_PROVIDER', 'ollama')
@patch('langchain_ollama.OllamaEmbeddings')
def test_get_embeddings_ollama(mock_ollama):
    embeddings = get_embeddings()
    mock_ollama.assert_called_once()
    assert embeddings == mock_ollama.return_value

@patch('src.embeddings.EMBED_PROVIDER', 'google')
@patch('langchain_google_genai.GoogleGenerativeAIEmbeddings')
def test_get_embeddings_google(mock_google):
    embeddings = get_embeddings()
    mock_google.assert_called_once()
    assert embeddings == mock_google.return_value
