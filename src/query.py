from langchain_chroma import Chroma
from embeddings import get_embeddings
import sqlite3
from pathlib import Path

from config import *

FTS_DB = "data/content_fts.sqlite"

def get_retriever():
    embeddings = get_embeddings()

    db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )

    return db.as_retriever(
        search_kwargs={
            "k": 5
        }
    )

def keyword_search(query, k=5):
    """Performs a full-text search using SQLite FTS5."""
    try:
        conn = sqlite3.connect(FTS_DB)
        cursor = conn.cursor()
        # Use the FTS5 MATCH operator for fast keyword search
        # We use a simple approach: split query into words and join with AND
        words = query.split()
        fts_query = " AND ".join([f'"{w}"' for w in words if len(w) > 2])
        
        if not fts_query:
            return []

        cursor.execute(f"SELECT path, content FROM documents_fts WHERE documents_fts MATCH ? ORDER BY rank LIMIT ?", (fts_query, k))
        results = cursor.fetchall()
        conn.close()
        
        from langchain_core.documents import Document
        return [Document(page_content=content, metadata={"source": path}) for path, content in results]
    except Exception as e:
        print(f"Keyword search error: {e}")
        return []

def retrieve(question, filter_dict=None, k=5):
    retriever = get_retriever()
    retriever.search_kwargs["k"] = k
    
    if filter_dict:
        # Chroma filter format: {"instrument": "ZOOM"}
        retriever.search_kwargs["filter"] = filter_dict
        
    # 1. Vector Search
    docs = retriever.invoke(question)
    
    # 2. Keyword Search
    kw_docs = keyword_search(question, k=k)
    
    # 3. Combine results, removing duplicates based on source path
    combined_docs = []
    seen_paths = set()
    
    for doc in docs + kw_docs:
        path = doc.metadata.get("source")
        if path and path not in seen_paths:
            combined_docs.append(doc)
            seen_paths.add(path)
            
    return combined_docs[:k]
