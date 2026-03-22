import uuid
from utils.helpers import fetch_content_from_url
from utils.chunking import chunk_text
from db.vector_store import vector_store

def handle_upload(payload: dict) -> str:
    content = (payload.get("text") or "").strip()
    url = (payload.get("url") or "").strip()
    
    if url:
        fetched = fetch_content_from_url(url)
        if fetched:
            content += "\n" + fetched
            
    if not content:
        raise ValueError("No viable content found in payload or URL.")
        
    bot_id = f"bot_{uuid.uuid4().hex[:8]}"
    chunks = chunk_text(content, max_chars=800, overlap_chars=150)
    
    if not chunks:
        raise ValueError("Content was too short or empty to chunk.")
        
    success = vector_store.add_chunks(bot_id, chunks)
    if not success:
        raise RuntimeError("Failed to store chunks in vector store.")
        
    return bot_id
