
Install Langchain

conda create --name langchain-env 
conda activate langchain-env

Python packages
pip install -r requirements.txt
pip install langchain-ollama
pip install langchain


Please create a fully local, private "NeutronGPT" that can search and reason over \~10,000 ISIS, ILL, ESS, Mantid, NeXus and internal neutron-scattering Markdown documents using Ollama.
It should be a classic **RAG (Retrieval Augmented Generation)** architecture:

1. Load Markdown files.
2. Extract the abstract of each document and uses an LLM to generate 2-5 key takeaways for indexing
3. Create embeddings.
4. Store in a vector database (ChromaDB).
5. Retrieve relevant chunks for a user query.
6. Store metadata (instrument, technique, facility, authors, title, date, Source Fulltext URL, journal identifier, DOI).
8. Pass retrieved context to an LLM for answering.

To support a **knowledge base with \~10,000 Markdown files**:

* Support incremental updates.
* Separate indexing from querying.
* Add source citations to answers.
* Consider hybrid search (vector + keyword) later.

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

- Never edit files under `./Source/`.

***

# Recommended Models

## LLM

```bash
ollama pull gemma4:cloud
```

because it performs very well on technical documentation.

***

## Embedding Model

Do NOT use the LLM itself for embeddings.

For scientific documentation:

```text
mxbai-embed-large
```

is usually a good choice.

***

# LangChain + Ollama Chatbot

```python
# chatbot.py

template = """
You are a neutron scattering expert.

Answer the question using ONLY the supplied context.

Context:
{context}

Question:
{question}

Provide:
1. Answer
3. Sources used
"""

***

Useful metadata fields:

```text
instrument
beamline
facility
technique
sample_type
year
authors
title
date
DOI
Source Fulltext URL
```

***

# Scaling to 10,000 Markdown Files

For 10,000 files:

```text
10000 files
≈ 100 chunks/file
≈ 1,000,000 chunks
```

At that scale you should:

* batch embedding generation
* avoid rebuilding the database every run
* store document hashes
* only re-index changed files
* use Chroma persistent storage

***



