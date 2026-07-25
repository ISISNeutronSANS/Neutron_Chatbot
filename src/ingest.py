import hashlib
import sqlite3
from pathlib import Path
from tqdm import tqdm

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from embeddings import get_embeddings
from langchain_community.vectorstores import Chroma

from config import *
from metadata import extract_metadata

# Database to track file hashes for incremental updates
HASH_DB = "data/hash_db.sqlite"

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
    embeddings = get_embeddings()
    
    # Initialize Chroma client
    db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )

    markdown_files = list(Path(DOC_PATH).rglob("*.md"))
    # Limit to 2000 files as per user request
    markdown_files = markdown_files[:2000]
    print(f"Found {len(markdown_files)} markdown files to process")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    processed_count = 0
    
    for file in tqdm(markdown_files, desc="Processing files"):
        current_hash = get_file_hash(file)
        if not should_process(conn, file, current_hash):
            continue
            
        # For incremental update: remove existing chunks for this file
        # Since we don't have a simple 'delete by metadata', we'd ideally track chunk IDs.
        # For this version, we will just add them. To properly handle updates,
        # we'd need to store which IDs belong to which file.
        # Simplified: we just add. A more robust way is to use a unique ID for each chunk.
        
        try:
            loader = TextLoader(str(file), encoding="utf8")
            docs = loader.load()
            
            for doc in docs:
                content = doc.page_content
                doc.metadata = extract_metadata(file, content)

            chunks = splitter.split_documents(docs)
            
            # Use custom IDs for chunks to allow updates: file_path + index
            chunk_ids = [f"{file}_{i}" for i in range(len(chunks))]
            
            db.add_documents(chunks, ids=chunk_ids)
            
            update_hash(conn, file, current_hash)
            processed_count += 1
        except Exception as e:
            print(f"Error processing {file}: {e}")

    conn.close()
    print(f"Ingestion complete. Processed {processed_count} new or updated files.")

if __name__ == "__main__":
    ingest()
