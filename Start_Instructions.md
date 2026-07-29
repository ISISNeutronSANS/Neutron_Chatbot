
Install Langchain

conda create --name langchain-env 
conda activate langchain-env

Python packages
pip install -r requirements.txt
pip install langchain-ollama
pip install langchain


Please create a fully local, private "NeutronGPT" that can search and reason over \~10,000 ISIS, ILL, ESS, Mantid, NeXus and internal neutron-scattering Markdown documents using Ollama. The idea of this project comes from https://medium.com/@connect.hashblock/from-markdown-files-to-ai-chatbot-my-local-docs-q-a-setup-c0c4e6a2cf24


As an example, a simple script to interact from langchain with Ollama is: 

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama.llms import OllamaLLM
template = "Question: {question} Answer: Let's think step by step."
prompt = ChatPromptTemplate.from_template(template)
model = OllamaLLM(model="llama3.1")
chain = prompt | model
response = chain.invoke({"question": "What is LangChain?"})
print(response)

This needs to be modified for other AI model providers.

The Medium article describes a classic **RAG (Retrieval Augmented Generation)** architecture:

1. Load Markdown files.
2. Extract the abstract of each document and uses an LLM to generate 2-5 key takeaways for indexing
3. Create embeddings.
4. Store in a vector database (ChromaDB).
5. Retrieve relevant chunks for a user query.
6. Pass retrieved context to an LLM for answering. [\[Medium\]](https://medium.com/@connect.hashblock/from-markdown-files-to-ai-chatbot-my-local-docs-q-a-setup-c0c4e6a2cf24)

For a **neutron scattering knowledge base with \~10,000 Markdown files**, I would make a few important modifications:

* Use anembedding model via a selected model.
* Store metadata (instrument, technique, facility, authors, title, date, Source Fulltext URL, journal identifier, DOI).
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

For neutron scattering documentation:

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

# requirements.txt

```text
langchain
langchain-community
langchain-ollama
chromadb
unstructured
markdown
pypdf
tqdm
```

***

# Configuration

```python
# config.py

DOC_PATH = "./data/markdown"
CHROMA_PATH = "./data/chroma_db"

LLM_MODEL = "gemma4:cloud"
EMBED_MODEL = "mxbai-embed-large"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
```

***

# Ingestion Script

`ingest.py`

```python
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

from config import *

documents = []

for file in Path(DOC_PATH).rglob("*.md"):

    loader = TextLoader(
        str(file),
        encoding="utf8"
    )

    docs = loader.load()

    for doc in docs:
        doc.metadata["source"] = str(file)

    documents.extend(docs)

print(f"Loaded {len(documents)} markdown files")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)

chunks = splitter.split_documents(documents)

print(f"Generated {len(chunks)} chunks")

embeddings = OllamaEmbeddings(
    model=EMBED_MODEL
)

db = Chroma.from_documents(
    chunks,
    embedding=embeddings,
    persist_directory=CHROMA_PATH
)

print("Index complete")
```

***

# Query Engine

`query.py`

```python
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings

from config import *

embeddings = OllamaEmbeddings(
    model=EMBED_MODEL
)

db = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings
)

retriever = db.as_retriever(
    search_kwargs={
        "k": 5
    }
)

def retrieve(question):

    docs = retriever.get_relevant_documents(
        question
    )

    return docs
```

***

# LangChain + Ollama Chatbot

This expands your example into a proper RAG workflow.

```python
# chatbot.py

from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

from query import retrieve

model = OllamaLLM(
    model="gemma4:cloud"
)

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

prompt = ChatPromptTemplate.from_template(
    template
)

chain = prompt | model

while True:

    question = input("\nQuestion: ")

    docs = retrieve(question)

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    response = chain.invoke(
        {
            "context": context,
            "question": question
        }
    )

    print("\nAnswer:\n")
    print(response)

    print("\nSources:")
    for doc in docs:
        print(doc.metadata["source"])
```

***

# Neutron-Scattering Specific Enhancements

For 10,000 documents enrich metadata during ingestion:

```python
doc.metadata["instrument"] = "ZOOM"
doc.metadata["facility"] = "ISIS"
doc.metadata["technique"] = "SANS"
```

Then retrieval can be filtered:

```python
retriever = db.as_retriever(
    search_kwargs={
        "k": 10,
        "filter": {
            "instrument": "ZOOM"
        }
    }
)
```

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
* eventually evaluate Qdrant if the collection grows beyond a few million chunks

***

# Roadmap

**Phase 1**
TO DO:
* Markdown ingestion
* ChromaDB
* Ollama
* Terminal chatbot

Future Workpackages:

**Phase 2**

* Streamlit web UI
* Source links
* Metadata filters

**Phase 3**

* PDF and instrument manuals
* Experiment logs
* SASView documentation
* Mantid documentation
* NeXus definitions

**Phase 4**

* Agent capable of:
  * finding reduction workflows
  * suggesting Mantid scripts
  * identifying suitable ISIS instruments
  * answering scattering theory questions from your documentation


