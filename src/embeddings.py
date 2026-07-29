from config import EMBED_PROVIDER, OLLAMA_EMBED_MODEL, GOOGLE_EMBED_MODEL

def get_embeddings():
    if EMBED_PROVIDER == "google":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        return GoogleGenerativeAIEmbeddings(
            model=GOOGLE_EMBED_MODEL
        )
    else:
        from langchain_ollama import OllamaEmbeddings
        return OllamaEmbeddings(
            model=OLLAMA_EMBED_MODEL
        )

