# src/llm.py
from typing import Any, List, Optional
from config import LLM_PROVIDER, OLLAMA_LLM_MODEL, GOOGLE_LLM_MODEL
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration

class Gemma4ChatVertexAI(BaseChatModel):
    endpoint: Any = None
    model_name: str = "publishers/google/models/gemma4@gemma-4-26b-a4b-it"
    project: str = "prj-d-isis-vtxai-wc5y"
    location: str = "us-central1"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        # Format conversation messages for Vertex AI Model Garden chatCompletions schema
        formatted_messages = []
        for msg in messages:
            role = "user"
            if msg.type == "human" or msg.type == "user":
                role = "user"
            elif msg.type == "ai" or msg.type == "assistant":
                role = "assistant"
            elif msg.type == "system":
                role = "system"
            formatted_messages.append({
                "role": role,
                "content": [{"type": "text", "text": msg.content}]
            })

        instances = [
            {
                "@requestFormat": "chatCompletions",
                "messages": formatted_messages,
                "max_tokens": 2048,
            }
        ]

        # Invoke model inference on the deployed Endpoint
        response = self.endpoint.predict(instances=instances)
        content = response.predictions["choices"][0]["message"]["content"]
        
        message = AIMessage(content=content)
        generation = ChatGeneration(message=message)
        return ChatResult(generations=[generation])

    @property
    def _llm_type(self) -> str:
        return "gemma4-vertexai-endpoint"


_cached_llm = None

def get_llm():
    global _cached_llm
    if LLM_PROVIDER == "google":
        if _cached_llm is not None:
            return _cached_llm

        import os
        import vertexai
        from vertexai import model_garden
        from google.cloud import aiplatform
        import google.auth

        project = os.getenv("GOOGLE_CLOUD_PROJECT", "prj-d-isis-vtxai-wc5y")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        if location == "global":
            location = "us-central1"

        # Set GOOGLE_APPLICATION_CREDENTIALS if it is present and not set
        if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS") and os.path.exists("application_default_credentials.json"):
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "application_default_credentials.json"

        # Explicitly load default credentials to initialize Vertex AI
        try:
            credentials, _ = google.auth.default()
        except Exception as e:
            print(f"Warning: Failed to load Google Application Default Credentials: {e}")
            credentials = None

        vertexai.init(project=project, location=location, credentials=credentials)
        aiplatform.init(project=project, location=location, credentials=credentials)

        # Look up or deploy the endpoint
        print("Checking for existing Gemma4 endpoints on Vertex AI...")
        try:
            endpoints = aiplatform.Endpoint.list()
            endpoint = None
            for ep in endpoints:
                if "gemma" in ep.display_name.lower():
                    endpoint = ep
                    break
        except Exception as e:
            print(f"Error listing endpoints: {e}")
            endpoint = None

        if endpoint is None:
            print("No existing Gemma endpoint found. Deploying a new Gemma4 endpoint...")
            try:
                model = model_garden.OpenModel("publishers/google/models/gemma4@gemma-4-26b-a4b-it")
                endpoint = model.deploy(accept_eula=True)
                print(f"Model successfully deployed to endpoint: {endpoint.resource_name}")
            except Exception as e:
                print(f"Error deploying model: {e}")
                raise e

        _cached_llm = Gemma4ChatVertexAI(
            endpoint=endpoint,
            project=project,
            location=location
        )
        return _cached_llm
    else:
        from langchain_ollama import OllamaLLM
        return OllamaLLM(
            model=OLLAMA_LLM_MODEL
        )
