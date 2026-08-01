from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from query import retrieve
from llm import get_llm

_chain = None

def get_chain():
    global _chain
    if _chain is None:
        model = get_llm()
        template = """
You are a neutron scattering expert. 

Provide an overview and summary of the relevant documents from the supplied context to answer the question. If the answer is not in the context, state that you do not know.

Context:
{context}

Question:
{question}

Provide:
1. A clear and concise Answer/Overview.
2. A "Sources" section listing the file paths of the documents used.
"""
        prompt = ChatPromptTemplate.from_template(template)
        _chain = prompt | model | StrOutputParser()
    return _chain

def chat():
    print("--- NeutronGPT Loaded ---")
    print("Type 'exit' or 'quit' to stop. Type 'filter <key=value>' to add a metadata filter.")
    
    current_filter = {}

    while True:
        user_input = input("\nQuestion: ").strip()
        
        if user_input.lower() in ["exit", "quit"]:
            break
            
        if user_input.startswith("filter "):
            try:
                filter_str = user_input.replace("filter ", "").strip()
                key, value = filter_str.split("=")
                current_filter[key] = value
                print(f"Filter updated: {current_filter}")
                continue
            except ValueError:
                print("Invalid filter format. Use: filter instrument=ZOOM")
                continue

        if not user_input:
            continue

        # Retrieve relevant documents (up to top 40)
        docs = retrieve(user_input, filter_dict=current_filter, k=40)

        if not docs:
            print("\nNo relevant documents found in the knowledge base.")
            continue

        # Format context with metadata for each relevant publication for a better overview
        context_parts = []
        for i, doc in enumerate(docs):
            source = doc.metadata.get("source", "Unknown")
            title = doc.metadata.get("title", "Unknown Title")
            author = doc.metadata.get("author", "Unknown Author")
            date = doc.metadata.get("date", "Unknown Date")
            context_parts.append(
                f"Document [{i+1}]:\n"
                f"Title: {title}\n"
                f"Author: {author}\n"
                f"Date: {date}\n"
                f"Source Path: {source}\n"
                f"Content Summary:\n{doc.page_content}\n"
                "----------------------------------------"
            )
        context = "\n\n".join(context_parts)

        chain = get_chain()
        response = chain.invoke(
            {
                "context": context,
                "question": user_input
            }
        )

        print("\nAnswer:\n")
        print(response)

        print("\n--- Technical Sources ---")
        for doc in docs:
            source = doc.metadata.get('source', 'Unknown')
            url = doc.metadata.get('url', 'Unknown')
            if url and url != "Unknown":
                print(f"- {source} (URL: {url})")
            else:
                print(f"- {source}")

if __name__ == "__main__":
    chat()
