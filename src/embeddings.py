from config import EMBED_PROVIDER, OLLAMA_EMBED_MODEL, GOOGLE_EMBED_MODEL

def get_embeddings():
    if EMBED_PROVIDER == "google":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        import google.auth
        import os

        credentials = None
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            try:
                credentials, _ = google.auth.default()
            except Exception as e:
                print(f"Warning: Failed to load Google Application Default Credentials: {e}")

        return GoogleGenerativeAIEmbeddings(
            model=GOOGLE_EMBED_MODEL,
            credentials=credentials
        )
    else:
        from langchain_ollama import OllamaEmbeddings
        return OllamaEmbeddings(
            model=OLLAMA_EMBED_MODEL
        )

