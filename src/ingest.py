import hashlib
import sqlite3
from pathlib import Path
from tqdm import tqdm

from langchain_community.document_loaders import TextLoader
from embeddings import get_embeddings
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM

from config import *
from metadata import extract_metadata, extract_abstract

# Database to track file hashes for incremental updates
HASH_DB = "data/hash_db.sqlite"
FTS_DB = "data/content_fts.sqlite"

def get_file_hash(file_path):
    hasher = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    return hasher.hexdigest()

def init_hash_db():
    conn = sqlite3.connect(HASH_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, hash TEXT)")
    return conn

def init_fts_db():
    conn = sqlite3.connect(FTS_DB)
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(path, content)")
    return conn

def should_process(conn, file_path, current_hash):
    cursor = conn.cursor()
    cursor.execute("SELECT hash FROM files WHERE path = ?", (str(file_path),))
    row = cursor.fetchone()
    if row is None or row[0] != current_hash:
        return True
    return False

def update_hash(conn, file_path, current_hash):
    conn.execute("INSERT OR REPLACE INTO files (path, hash) VALUES (?, ?)", (str(file_path), current_hash))
    conn.commit()

def ingest():
    conn = init_hash_db()
    fts_conn = init_fts_db()
    embeddings = get_embeddings()
    
    # Initialize Chroma client
    db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )

    markdown_files = list(Path(DOC_PATH).rglob("*.md"))
    print(f"Found {len(markdown_files)} markdown files")

    # LLM for summarization
    summary_model = OllamaLLM(model=LLM_MODEL)
    
    processed_count = 0
    
    for file in tqdm(markdown_files, desc="Processing files"):
        current_hash = get_file_hash(file)
        if not should_process(conn, file, current_hash):
            continue
            
        try:
            loader = TextLoader(str(file), encoding="utf8")
            docs = loader.load()
            
            if not docs:
                continue

            content = docs[0].page_content
            metadata = extract_metadata(file, content)
            abstract = extract_abstract(content)
            
            if not abstract:
                print(f"No abstract found for {file}, skipping...")
                continue

            # Summarize abstract into 2-5 key takeaways
            # If abstract is too short, just use it as is to avoid LLM refusals
            if len(abstract) < 1000:
                summary = abstract
            else:
                summary_prompt = f"Summarize the following abstract into 2-5 concise key takeaway points. Use a bulleted list. If the text is already very short (<1000 characters), just return it as a list of points.\n\nAbstract:\n{abstract}"
                summary = summary_model.invoke(summary_prompt)
                
                # Sanity check: if the LLM responded with a refusal or request for more info, fallback to original abstract
                refusal_keywords = ["please provide", "paste the complete text", "cannot summarize", "only provided the word"]
                if any(kw in summary.lower() for kw in refusal_keywords):
                    summary = abstract
            
            # Create a document with the summary as content
            from langchain_core.documents import Document
            doc = Document(
                page_content=summary,
                metadata=metadata
            )
            
            # Use file path as unique ID to allow easy updates
            db.add_documents([doc], ids=[str(file)])
            
            # Update FTS index with full content
            fts_conn.execute("INSERT INTO documents_fts(documents_fts, path, content) VALUES (?, ?, ?)", ("delete", str(file), "")) 
            # Note: FTS5 deletion requires a specific syntax or just clearing. 
            # Actually, for simplicity, we'll just use a standard DELETE and INSERT if it were a normal table, 
            # but since it's FTS5, the most reliable way to "replace" is to delete by matching the path 
            # (if path was not a unique index, but FTS5 doesn't have traditional PKs).
            # A better way to handle updates in FTS5 is to use a contentless table or just rebuild.
            # But for this use case, we'll use a simple approach:
            fts_conn.execute("DELETE FROM documents_fts WHERE path = ?", (str(file),))
            fts_conn.execute("INSERT INTO documents_fts(path, content) VALUES (?, ?)", (str(file), content))
            fts_conn.commit()
            
            update_hash(conn, file, current_hash)
            processed_count += 1
        except Exception as e:
            print(f"Error processing {file}: {e}")

    conn.close()
    fts_conn.close()
    print(f"Ingestion complete. Processed {processed_count} new or updated files.")

if __name__ == "__main__":
    ingest()
