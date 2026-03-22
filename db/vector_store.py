import threading
from langchain_community.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.docstore.document import Document

class VectorStore:
    def __init__(self):
        self.lock = threading.Lock()
        self._embeddings = None
        self.stores = {} # bot_id -> InMemoryVectorStore
        
    @property
    def embeddings(self):
        if self._embeddings is None:
            print("Loading HuggingFace embeddings... this may take a moment.")
            self._embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
            print("Embeddings loaded!")
        return self._embeddings
        
    def add_chunks(self, bot_id: str, chunks: list[str]) -> bool:
        if not chunks:
            return False
            
        docs = [Document(page_content=c, metadata={"bot_id": bot_id}) for c in chunks]
        
        try:
            with self.lock:
                if bot_id not in self.stores:
                    # Initialize an empty array for local vector ops
                    self.stores[bot_id] = InMemoryVectorStore.from_documents(docs, self.embeddings)
                else:
                    self.stores[bot_id].add_documents(docs)
            return True
        except Exception as e:
            print(f"Error adding chunks to HF vector store: {e}")
            return False

    def query_similarity(self, bot_id: str, query: str, n_results: int = 5) -> list[str]:
        with self.lock:
            if bot_id not in self.stores:
                return []
            store = self.stores[bot_id]
            
        try:
            results = store.similarity_search(query, k=n_results)
            return [doc.page_content for doc in results]
        except Exception as e:
            print(f"Error searching vector store: {e}")
            return []

vector_store = VectorStore()
