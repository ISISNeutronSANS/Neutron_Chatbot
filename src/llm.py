# src/llm.py
from config import LLM_PROVIDER, OLLAMA_LLM_MODEL, GOOGLE_LLM_MODEL

def get_llm():
    if LLM_PROVIDER == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=GOOGLE_LLM_MODEL,
            temperature=0.0
        )
    else:
        from langchain_ollama import OllamaLLM
        return OllamaLLM(
            model=OLLAMA_LLM_MODEL
        )
