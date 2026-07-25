import pytest
from unittest.mock import patch, MagicMock
from src.query import get_retriever, retrieve

@patch('src.query.Chroma')
@patch('src.query.get_embeddings')
def test_get_retriever(mock_get_embeddings, mock_chroma):
    mock_embeddings = MagicMock()
    mock_get_embeddings.return_value = mock_embeddings
    
    mock_db = MagicMock()
    mock_chroma.return_value = mock_db
    
    retriever = get_retriever()
    
    # Verify Chroma was initialized with correct parameters
    mock_chroma.assert_called_once()
    # Check if as_retriever was called
    mock_db.as_retriever.assert_called_once_with(
        search_kwargs={"k": 5}
    )
    assert retriever == mock_db.as_retriever.return_value

@patch('src.query.get_retriever')
def test_retrieve_without_filter(mock_get_retriever):
    mock_retriever = MagicMock()
    mock_get_retriever.return_value = mock_retriever
    
    question = "What is neutron scattering?"
    retrieve(question)
    
    mock_retriever.invoke.assert_called_once_with(question)

@patch('src.query.get_retriever')
def test_retrieve_with_filter(mock_get_retriever):
    mock_retriever = MagicMock()
    mock_retriever.search_kwargs = {}
    mock_get_retriever.return_value = mock_retriever
    
    question = "What is neutron scattering?"
    filter_dict = {"instrument": "ZOOM"}
    retrieve(question, filter_dict=filter_dict)
    
    # Verify filter was added to search_kwargs
    assert mock_retriever.search_kwargs["filter"] == filter_dict
    mock_retriever.invoke.assert_called_once_with(question)
