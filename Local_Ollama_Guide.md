# Local Ollama Setup & Running Guide

This guide provides step-by-step instructions to configure, initialize, and run **NeutronGPT** fully locally on your machine using **Ollama**. Running locally ensures complete data privacy and removes external service/network dependencies.

---

## 1. Prerequisites: Install Ollama

Ollama is a lightweight tool that allows you to run large language models and embeddings locally.

1. **Download Ollama**: Visit [ollama.com](https://ollama.com) and download the installer for your operating system (Windows, macOS, or Linux).
2. **Install**: Run the installer and follow the prompt.
3. **Start the Service**: Once installed, ensure the Ollama app/service is running in the background (you should see the Ollama icon in your taskbar tray on Windows/macOS).

---

## 2. Pull the Required Models

NeutronGPT is pre-configured to use specific, high-performing local models. Run the following commands in your terminal to download them:

### A. Large Language Model (LLM)
For generating key takeaways and answering questions:
```bash
ollama pull gemma4:cloud
```

### B. Embedding Model
For converting summarized abstracts into vector representations:
```bash
ollama pull mxbai-embed-large
```

*Note: The download size may take a few minutes depending on your internet connection speed. You can verify downloaded models by running `ollama list`.*

---

## 3. Project Configuration

Your project needs to be toggled to use the `ollama` provider. This is handled via the `.env` file in the root of the project.

Verify that your `.env` file has the following lines (without any Google API keys or credentials):

```env
LLM_PROVIDER=ollama
EMBED_PROVIDER=ollama
```

---

## 4. Running the Application via Virtual Environment

To prevent missing module errors (such as `ModuleNotFoundError: No module named 'langchain_google_genai'`), **always use the project's local virtual environment (`venv`)** where all dependencies from `requirements.txt` are installed.

### A. Activate & Run Tests
Make sure both the root and `src/` directories are in the Python search path.

**On Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python -m pytest
```

**On Windows (Command Prompt):**
```cmd
set PYTHONPATH=src;.
venv\Scripts\python -m pytest
```

**On macOS / Linux:**
```bash
export PYTHONPATH="src:."
venv/bin/python -m pytest
```

### B. Indexing / Ingesting Documents
Once Ollama is running and both models have been downloaded, run the ingestion process:

**On Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python src/ingest.py
```

### C. Launching the Chatbot
Start the interactive command-line chatbot:

**On Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python src/chatbot.py
```

---

## 5. Troubleshooting Local Execution

### "Connection Refused" Error
If Python outputs a connection error when communicating with Ollama, the Ollama background service is not running. 
- **Solution**: Open the Ollama application, or manually start it from your terminal using:
  ```bash
  ollama serve
  ```

### "Model not found" Error
If you receive an error saying a model is not found:
- **Solution**: Run `ollama list` to check if `gemma4:cloud` and `mxbai-embed-large` are present. If not, re-run:
  ```bash
  ollama pull gemma4:cloud
  ollama pull mxbai-embed-large
  ```
