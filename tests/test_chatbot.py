import pytest
from unittest.mock import patch, MagicMock
from src.chatbot import chat

@patch('src.chatbot.input')
@patch('src.chatbot.print')
@patch('src.chatbot.retrieve')
@patch('src.chatbot.get_chain')
def test_chat_exit(mock_get_chain, mock_retrieve, mock_print, mock_input):
    # Simulate user typing 'exit'
    mock_input.return_value = 'exit'
    
    chat()
    
    mock_input.assert_called_once()
    # Should stop immediately

@patch('src.chatbot.input')
@patch('src.chatbot.print')
@patch('src.chatbot.retrieve')
@patch('src.chatbot.get_chain')
def test_chat_filter_update(mock_get_chain, mock_retrieve, mock_print, mock_input):
    # Simulate user: filter instrument=ZOOM -> exit
    mock_input.side_effect = ['filter instrument=ZOOM', 'exit']
    
    chat()
    
    # Verify filter update message was printed
    mock_print.assert_any_call("Filter updated: {'instrument': 'ZOOM'}")

@patch('src.chatbot.input')
@patch('src.chatbot.print')
@patch('src.chatbot.retrieve')
@patch('src.chatbot.get_chain')
def test_chat_query_flow(mock_get_chain, mock_retrieve, mock_print, mock_input):
    # Simulate user: Question -> exit
    mock_input.side_effect = ['What is it?', 'exit']
    
    # Mock retrieve to return a mock doc
    mock_doc = MagicMock()
    mock_doc.page_content = "Relevant content"
    mock_doc.metadata = {"source": "test.md"}
    mock_retrieve.return_value = [mock_doc]
    
    # Mock LLM response
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = "The answer is X"
    mock_get_chain.return_value = mock_chain
    
    chat()
    
    # Verify retrieve was called
    mock_retrieve.assert_called_once_with('What is it?', filter_dict={}, k=40)
    # Verify chain was invoked
    mock_chain.invoke.assert_called_once()
    # Verify answer was printed
    mock_print.assert_any_call("\nAnswer:\n")
    mock_print.assert_any_call("The answer is X")

@patch('src.chatbot.input')
@patch('src.chatbot.print')
@patch('src.chatbot.retrieve')
def test_chat_no_docs(mock_retrieve, mock_print, mock_input):
    mock_input.side_effect = ['Empty question', 'exit']
    mock_retrieve.return_value = []
    
    chat()
    
    mock_print.assert_any_call("\nNo relevant documents found in the knowledge base.")

@patch('src.chatbot.input')
@patch('src.chatbot.print')
def test_chat_invalid_filter(mock_print, mock_input):
    mock_input.side_effect = ['filter invalid', 'exit']
    
    chat()
    
    mock_print.assert_any_call("Invalid filter format. Use: filter instrument=ZOOM")
