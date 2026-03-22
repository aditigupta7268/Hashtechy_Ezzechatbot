from db.vector_store import vector_store

def retrieve_context(bot_id: str, query: str) -> list[str]:
    return vector_store.query_similarity(bot_id, query, n_results=4)
