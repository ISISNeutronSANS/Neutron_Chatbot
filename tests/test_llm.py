import pytest
from unittest.mock import patch, MagicMock
from src.llm import get_llm

@patch('src.llm.LLM_PROVIDER', 'ollama')
@patch('langchain_ollama.OllamaLLM')
def test_get_llm_ollama(mock_ollama):
    llm = get_llm()
    mock_ollama.assert_called_once()
    assert llm == mock_ollama.return_value

@patch('src.llm.LLM_PROVIDER', 'google')
@patch('google.auth.default')
@patch('os.getenv')
@patch('vertexai.init')
@patch('google.cloud.aiplatform.init')
@patch('google.cloud.aiplatform.Endpoint.list')
def test_get_llm_google(mock_endpoint_list, mock_aiplatform_init, mock_vertex_init, mock_getenv, mock_auth_default):
    import src.llm
    src.llm._cached_llm = None

    mock_getenv.side_effect = lambda key, default=None: "application_default_credentials.json" if key == "GOOGLE_APPLICATION_CREDENTIALS" else default
    mock_auth_default.return_value = ("mocked_credentials", "mocked_project")

    mock_endpoint = MagicMock()
    mock_endpoint.display_name = "gemma-4-endpoint"
    mock_endpoint_list.return_value = [mock_endpoint]

    llm = get_llm()

    mock_vertex_init.assert_called_once_with(
        project="prj-d-isis-vtxai-wc5y",
        location="us-central1",
        credentials="mocked_credentials"
    )
    mock_aiplatform_init.assert_called_once_with(
        project="prj-d-isis-vtxai-wc5y",
        location="us-central1",
        credentials="mocked_credentials"
    )
    mock_endpoint_list.assert_called_once()

    assert isinstance(llm, src.llm.Gemma4ChatVertexAI)
    assert llm.endpoint == mock_endpoint
