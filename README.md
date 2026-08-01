# NeutronGPT

NeutronGPT is a private, local RAG (Retrieval Augmented Generation) system designed for reasoning over neutron-scattering documentation from ISIS, ILL, ESS, Mantid, and NeXus.

## Architecture

- **LLM**: Local `gemma4:cloud` via Ollama, or Cloud `gemini-1.5-flash` via Google GenAI.
- **Embedding Model**: Local `mxbai-embed-large` via Ollama, or Cloud `text-embedding-004` via Google GenAI.
- **Vector Store**: ChromaDB.
- **Framework**: LangChain.

***

# Recommended Architecture

```text
neutron-chatbot/
│
├── source/
│   └── markdown/
│       ├── instrument_guides/
│       ├── user_manuals/
│       ├── reduction_workflows/
│       ├── publications/
│       └── notes/   
│
├── src/
│   ├── ingest.py
│   ├── embeddings.py
│   ├── query.py
│   ├── chatbot.py
│   ├── metadata.py
│   ├── config.py
│   └── chroma_db/
│
├── tests/
│
├── requirements.txt
│
└── README.md
```

## Non-Negotiable Rules

- Never edit files under `./source/`.

***

## Setup & Configuration

### 1. Install Dependencies
Run the following in your virtual environment to install all required dependencies:
```bash
pip install -r requirements.txt
```

### 2. Configure Providers (`.env`)
Create/edit the `.env` file in the root directory to select your preferred provider.

#### Option A: Local Ollama (Recommended)
Follow the [Local Ollama Guide](Local_Ollama_Guide.md) for full instructions on installing and downloading models.
Configure your `.env` like this:
```env
LLM_PROVIDER=ollama
EMBED_PROVIDER=ollama
```

#### Option B: Google Cloud GenAI (Application Default Credentials)
If you are authorized on Google Cloud and have the necessary credentials, ensure the `application_default_credentials.json` file is present in the repository root. The system will automatically detect it and use it.
Configure your `.env` like this:
```env
LLM_PROVIDER=google
EMBED_PROVIDER=google
```

---

## Running the Application

Always ensure your python path is configured with the `src` and root directories.

### 1. Run the Test Suite
Ensure everything compiles and functions as expected:

**PowerShell (Windows):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python -m pytest
```

**CMD (Windows):**
```cmd
set PYTHONPATH=src;.
venv\Scripts\python -m pytest
```

**macOS / Linux:**
```bash
export PYTHONPATH="src:."
venv/bin/python -m pytest
```

### 2. Index Documents (Ingestion)
To index the documents located inside `source/markdown`:

**PowerShell (Windows):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python src/ingest.py
```

### 3. Start Chatbot
To start the interactive CLI chatbot:

**PowerShell (Windows):**
```powershell
$env:PYTHONPATH="src;."
venv\Scripts\python src/chatbot.py
```

   1 set PYTHONPATH=src;.
   2 set EMBED_PROVIDER=google
   3 set LLM_PROVIDER=google
   4 venv\Scripts\python src/chatbot.py

---

## Features

- **Incremental Indexing**: Only processes new or modified files using a hash-based tracking system.
- **Summarized Indexing**: Extracts the abstract of each document and uses an LLM to generate 2-5 key takeaways for indexing. This significantly reduces database size while maintaining core searchability.
- **Metadata Enrichment**: Automatically extracts instrument, facility, and technique from YAML frontmatter and folder paths.
- **Filtered Search**: Use the `filter key=value` command in the chatbot to narrow down results (e.g., `filter instrument=ZOOM`).
- **Citations**: Every answer includes the source file paths used for the response.
