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

Answer the question using ONLY the supplied context. If the answer is not in the context, state that you do not know.

Context:
{context}

Question:
{question}

Provide:
1. A clear and concise Answer.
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

        # Retrieve relevant documents
        docs = retrieve(user_input, filter_dict=current_filter)

        if not docs:
            print("\nNo relevant documents found in the knowledge base.")
            continue

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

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
