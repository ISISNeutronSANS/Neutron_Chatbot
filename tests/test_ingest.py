import pytest
import sqlite3
from pathlib import Path
from unittest.mock import patch, MagicMock
from src.ingest import (
    get_file_hash, 
    init_hash_db, 
    should_process, 
    update_hash, 
    ingest
)

@pytest.fixture
def temp_dir(tmp_path):
    return tmp_path

@pytest.fixture
def mock_db_path(temp_dir):
    return str(temp_dir / "hash_db.sqlite")

@pytest.fixture
def mock_fts_path(temp_dir):
    return str(temp_dir / "content_fts.sqlite")

def test_get_file_hash(temp_dir):
    file = temp_dir / "test.md"
    file.write_text("hello world")
    hash1 = get_file_hash(file)
    
    file.write_text("hello world")
    hash2 = get_file_hash(file)
    assert hash1 == hash2
    
    file.write_text("changed")
    hash3 = get_file_hash(file)
    assert hash1 != hash3

def test_hash_db_logic(mock_db_path):
    # Mock HASH_DB in src.ingest
    with patch('src.ingest.HASH_DB', mock_db_path):
        conn = init_hash_db()
        
        file_path = "test.md"
        file_hash = "abcdef123456"
        
        # Initially should process
        assert should_process(conn, Path(file_path), file_hash) is True
        
        # Update hash
        update_hash(conn, Path(file_path), file_hash)
        
        # Now should NOT process
        assert should_process(conn, Path(file_path), file_hash) is False
        
        # Different hash should process
        assert should_process(conn, Path(file_path), "different_hash") is True
        
        conn.close()

@patch('src.ingest.get_llm')
@patch('src.ingest.Chroma')
@patch('src.ingest.get_embeddings')
def test_ingest_flow(mock_get_embeddings, mock_chroma, mock_get_llm, temp_dir, mock_db_path, mock_fts_path):
    # Setup mock data
    markdown_dir = temp_dir / "markdown"
    markdown_dir.mkdir()
    file1 = markdown_dir / "test1.md"
    long_abstract = "This is a test abstract. " * 50 # 1250 characters, > 1000 threshold
    file1.write_text(f"---\ninstrument: ZOOM\n---\n## Abstract\n{long_abstract}")
    
    # Mock LLM response
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = "Summary: Key takeaway 1"
    mock_get_llm.return_value = mock_llm_instance

    # Override config paths and DB path
    with patch('src.ingest.DOC_PATH', str(markdown_dir)), \
         patch('src.ingest.CHROMA_PATH', str(temp_dir / "chroma")), \
         patch('src.ingest.HASH_DB', mock_db_path), \
         patch('src.ingest.FTS_DB', mock_fts_path):
        
        mock_db_instance = MagicMock()
        mock_chroma.return_value = mock_db_instance
        
        ingest()
        
        # Verify documents were added
        assert mock_db_instance.add_documents.called
        # Verify it processed 1 file
        assert mock_db_instance.add_documents.call_count == 1
        # Verify the content added was the summary
        args, kwargs = mock_db_instance.add_documents.call_args
        assert args[0][0].page_content == "Summary: Key takeaway 1"

@patch('src.ingest.get_llm')
@patch('src.ingest.Chroma')
@patch('src.ingest.get_embeddings')
def test_ingest_incremental(mock_get_embeddings, mock_chroma, mock_get_llm, temp_dir, mock_db_path, mock_fts_path):
    markdown_dir = temp_dir / "markdown"
    markdown_dir.mkdir()
    file1 = markdown_dir / "test1.md"
    file1.write_text("## Abstract\nContent 1")
    
    # Mock LLM response
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = "Summary 1"
    mock_get_llm.return_value = mock_llm_instance

    with patch('src.ingest.DOC_PATH', str(markdown_dir)), \
         patch('src.ingest.CHROMA_PATH', str(temp_dir / "chroma")), \
         patch('src.ingest.HASH_DB', mock_db_path), \
         patch('src.ingest.FTS_DB', mock_fts_path):
        
        mock_db_instance = MagicMock()
        mock_chroma.return_value = mock_db_instance
        
        # First run
        ingest()
        assert mock_db_instance.add_documents.call_count == 1
        
        # Second run without changes
        ingest()
        assert mock_db_instance.add_documents.call_count == 1 # Still 1 from first run
        
        # Modify file and run again
        file1.write_text("## Abstract\nContent 2")
        ingest()
        assert mock_db_instance.add_documents.call_count == 2

@patch('src.ingest.get_llm')
@patch('src.ingest.Chroma')
@patch('src.ingest.get_embeddings')
def test_ingest_limit(mock_get_embeddings, mock_chroma, mock_get_llm, temp_dir, mock_db_path, mock_fts_path):
    markdown_dir = temp_dir / "markdown"
    markdown_dir.mkdir()
    file1 = markdown_dir / "test1.md"
    file1.write_text("## Abstract\nContent 1")
    file2 = markdown_dir / "test2.md"
    file2.write_text("## Abstract\nContent 2")
    file3 = markdown_dir / "test3.md"
    file3.write_text("## Abstract\nContent 3")
    
    # Mock LLM response
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = "Summary"
    mock_get_llm.return_value = mock_llm_instance

    with patch('src.ingest.DOC_PATH', str(markdown_dir)), \
         patch('src.ingest.CHROMA_PATH', str(temp_dir / "chroma")), \
         patch('src.ingest.HASH_DB', mock_db_path), \
         patch('src.ingest.FTS_DB', mock_fts_path):
        
        mock_db_instance = MagicMock()
        mock_chroma.return_value = mock_db_instance
        
        # Test explicit limit
        ingest(limit=2)
        assert mock_db_instance.add_documents.call_count == 2
        
        # Reset call count
        mock_db_instance.add_documents.reset_mock()
        
        # Test environment variable limit
        with patch.dict('os.environ', {'INGEST_LIMIT': '1'}):
            ingest()
            assert mock_db_instance.add_documents.call_count == 1

