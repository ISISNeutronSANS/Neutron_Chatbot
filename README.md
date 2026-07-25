# NeutronGPT

NeutronGPT is a private, local RAG (Retrieval Augmented Generation) system designed for reasoning over neutron-scattering documentation from ISIS, ILL, ESS, Mantid, and NeXus.

## Architecture

- **LLM**: `gemma4:cloud` via Ollama
- **Embedding Model**: `mxbai-embed-large` via Ollama
- **Vector Store**: ChromaDB
- **Framework**: LangChain

## Setup

1. **Install Ollama** and pull the required models:
   ```bash
   ollama pull gemma4:cloud
   ollama pull mxbai-embed-large
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Prepare Data**:
   Place your Markdown files in `data/markdown/`.

4. **Index Documents**:
   ```bash
   python src/ingest.py
   ```

5. **Start Chatbot**:
   ```bash
   python src/chatbot.py
   ```

## Features

- **Incremental Indexing**: Only processes new or modified files using a hash-based tracking system.
- **Summarized Indexing**: Instead of splitting full text into many chunks, the system extracts the abstract of each document and uses an LLM to generate 2-5 key takeaways for indexing. This significantly reduces database size while maintaining core searchability.
- **Metadata Enrichment**: Automatically extracts instrument, facility, and technique from YAML frontmatter and folder paths.
- **Filtered Search**: Use the `filter key=value` command in the chatbot to narrow down results (e.g., `filter instrument=ZOOM`).
- **Citations**: Every answer includes the source file paths used for the response.
