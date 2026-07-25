from langchain_ollama import OllamaEmbeddings
from config import EMBED_MODEL

def get_embeddings():
    return OllamaEmbeddings(
        model=EMBED_MODEL
    )
