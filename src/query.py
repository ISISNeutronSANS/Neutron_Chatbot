from langchain_community.vectorstores import Chroma
from embeddings import get_embeddings

from config import *

def get_retriever():
    embeddings = get_embeddings()

    db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )

    return db.as_retriever(
        search_kwargs={
            "k": 5
        }
    )

def retrieve(question, filter_dict=None):
    retriever = get_retriever()
    
    if filter_dict:
        # Chroma filter format: {"instrument": "ZOOM"}
        retriever.search_kwargs["filter"] = filter_dict
        
    docs = retriever.invoke(question)
    return docs
