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
@patch('google.auth.default')
@patch('os.getenv')
@patch('langchain_google_genai.GoogleGenerativeAIEmbeddings')
def test_get_embeddings_google(mock_google, mock_getenv, mock_auth_default):
    mock_getenv.side_effect = lambda key, default=None: "application_default_credentials.json" if key == "GOOGLE_APPLICATION_CREDENTIALS" else default
    mock_auth_default.return_value = ("mocked_credentials", "mocked_project")

    embeddings = get_embeddings()
    mock_google.assert_called_once_with(
        model="text-embedding-004",
        credentials="mocked_credentials"
    )
    assert embeddings == mock_google.return_value
