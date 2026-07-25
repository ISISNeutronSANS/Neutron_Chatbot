import pytest
from pathlib import Path
from src.metadata import extract_metadata

def test_extract_metadata_with_yaml():
    content = """---
instrument: ZOOM
facility: ISIS
technique: Diffraction
author: John Doe
title: ZOOM Guide
date: 2023-01-01
doi: 10.1234/example
url: http://example.com
---
Some content here.
"""
    file_path = Path("test.md")
    metadata = extract_metadata(file_path, content)
    
    assert metadata["instrument"] == "ZOOM"
    assert metadata["facility"] == "ISIS"
    assert metadata["technique"] == "Diffraction"
    assert metadata["author"] == "John Doe"
    assert metadata["title"] == "ZOOM Guide"
    # Re-checking metadata.py:
    # metadata = { ..., "title": file_path.stem, ... }
    # if key in metadata: metadata[key] = value
    # So "title" from YAML should override file_path.stem.
    assert metadata["title"] == "ZOOM Guide"
    assert metadata["date"] == "2023-01-01"

def test_extract_metadata_partial_yaml():
    content = """---
instrument: ZOOM
---
Some content here.
"""
    file_path = Path("test.md")
    metadata = extract_metadata(file_path, content)
    
    assert metadata["instrument"] == "ZOOM"
    assert metadata["facility"] == "Unknown" # Should remain default

def test_extract_metadata_no_yaml_path_fallback():
    content = "Some content here."
    # Case 1: ISIS
    file_path = Path("source/markdown/isis/guide.md")
    metadata = extract_metadata(file_path, content)
    assert metadata["facility"] == "ISIS"
    
    # Case 2: ILL
    file_path = Path("source/markdown/ill/guide.md")
    metadata = extract_metadata(file_path, content)
    assert metadata["facility"] == "ILL"
    
    # Case 3: ESS
    file_path = Path("source/markdown/ess/guide.md")
    metadata = extract_metadata(file_path, content)
    assert metadata["facility"] == "ESS"
    
    # Case 4: Unknown
    file_path = Path("source/markdown/unknown/guide.md")
    metadata = extract_metadata(file_path, content)
    assert metadata["facility"] == "Unknown"

def test_extract_metadata_empty_content():
    content = ""
    file_path = Path("empty.md")
    metadata = extract_metadata(file_path, content)
    assert metadata["title"] == "empty"
    assert metadata["instrument"] == "Unknown"

def test_extract_metadata_with_real_file():
    file_path = Path("tests/test_publication.md")
    content = file_path.read_text(encoding="utf8")
    metadata = extract_metadata(file_path, content)
    
    assert metadata["id"] == "316797394"
    assert metadata["doi"] == "10.25358/openscience-3465"
    assert metadata["date"] == "2005"
    assert metadata["url"] == "http://openscience.ub.uni-mainz.de/bitstreams/295ba260-7d46-439b-b227-2035ba8a5fc0/download"
    assert metadata["title"] == "Strukturbildung doppelthydrophiler Blockcopolymere mit mehrwertigen organischen Gegenionen"
    assert metadata["links"] == "https://core.ac.uk/download/621753213.pdf"
    assert metadata["oai_id"] == "oai:openscience.ub.uni-mainz.de:20.500.12030/3467"
    assert metadata["author"] == "Reinhold, Frank"



