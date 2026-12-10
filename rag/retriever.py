try:
    __import__('pysqlite3')
    import sys
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass

import os
from langchain_chroma import Chroma
from langchain_community.embeddings import FastEmbedEmbeddings

CHROMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chroma_db")
COLLECTION_NAME = "business_docs"

_embeddings_instance = None

def get_embeddings():
    """Free local embeddings (no API key, no rate limits). Model auto-downloads once (~90MB)."""
    global _embeddings_instance
    if _embeddings_instance is None:
        _embeddings_instance = FastEmbedEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return _embeddings_instance

_vector_store_instance = None

def get_vector_store():
    global _vector_store_instance
    if _vector_store_instance is None:
        print("Initializing Vector Store...")
        embeddings = get_embeddings()
        _vector_store_instance = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=embeddings,
            collection_name=COLLECTION_NAME
        )
    return _vector_store_instance

def query_rag(query_text: str, k: int = 3):
    vector_store = get_vector_store()
    results = vector_store.similarity_search(query_text, k=k)
    return [doc.page_content for doc in results]

if __name__ == "__main__":
    print(f"Chroma DB Path: {CHROMA_PATH}")
    store = get_vector_store()
    print("Vector store initialized successfully.")