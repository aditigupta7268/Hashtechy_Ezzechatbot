from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List

from services.ingestion import handle_upload
from services.retrieval import retrieve_context
from services.llm import stream_chat_response
from services.stats import get_bot_stats

app = FastAPI(title="EzeeChatBot API")

class UploadRequest(BaseModel):
    text: Optional[str] = None
    url: Optional[str] = None

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    bot_id: str
    user_message: str
    conversation_history: List[ChatMessage] = []

@app.post("/upload")
def upload_knowledge(req: UploadRequest):
    if not req.text and not req.url:
        raise HTTPException(status_code=400, detail="Must provide either text or url")
        
    try:
        bot_id = handle_upload(req.model_dump())
        return {"bot_id": bot_id, "message": "Knowledge base ingested successfully."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Error: {str(e)}")

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    bot_id = req.bot_id
    query = req.user_message
    
    chunks = retrieve_context(bot_id, query)
    history_dict = [msg.model_dump() for msg in req.conversation_history]
    
    generator = stream_chat_response(bot_id, query, history_dict, chunks)
    return StreamingResponse(generator, media_type="text/event-stream")

@app.get("/stats/{bot_id}")
def stats_endpoint(bot_id: str):
    stats = get_bot_stats(bot_id)
    if "error" in stats:
        raise HTTPException(status_code=404, detail=stats["error"])
    return stats
