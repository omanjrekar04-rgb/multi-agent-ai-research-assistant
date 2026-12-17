import chromadb

# Local folder madhe ChromaDB start kara
client = chromadb.PersistentClient(path="./chroma_db")

# Collection (Table sarkha) tayar kara
collection = client.get_or_create_collection(name="research_docs")

# Sample documents (Tu ithe tuze swathache notes pan taku shakto)
documents = [
    "LangGraph is a library for building stateful, multi-actor applications with LLMs, supporting cycles and human-in-the-loop.",
    "ChromaDB is an open-source vector database used to store embeddings for Retrieval-Augmented Generation (RAG).",
    "Groq API provides ultra-fast inference for open-source LLMs like Llama 3 using LPU hardware.",
    "FastAPI is a modern, fast Python web framework for building REST APIs with automatic documentation."
]

ids = ["doc1", "doc2", "doc3", "doc4"]

# Data database madhe save kara
collection.add(documents=documents, ids=ids)
print("Data successfully ChromaDB madhe save jhala aahe!")