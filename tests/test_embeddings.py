import pytest
from unittest.mock import patch
from src.embeddings import get_embeddings
from src.config import EMBED_MODEL

def test_get_embeddings():
    with patch('src.embeddings.OllamaEmbeddings') as mock_embeddings:
        embeddings = get_embeddings()
        mock_embeddings.assert_called_once_with(model=EMBED_MODEL)
        assert embeddings == mock_embeddings.return_value
