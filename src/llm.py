# src/llm.py
from config import LLM_PROVIDER, OLLAMA_LLM_MODEL, GOOGLE_LLM_MODEL

def get_llm():
    if LLM_PROVIDER == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        import google.auth
        import os

        credentials = None
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            try:
                credentials, _ = google.auth.default()
            except Exception as e:
                print(f"Warning: Failed to load Google Application Default Credentials: {e}")

        return ChatGoogleGenerativeAI(
            model=GOOGLE_LLM_MODEL,
            temperature=0.0,
            credentials=credentials
        )
    else:
        from langchain_ollama import OllamaLLM
        return OllamaLLM(
            model=OLLAMA_LLM_MODEL
        )
