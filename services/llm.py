import os
import time
from google import genai
from google.genai import types
from db.memory_store import memory_store

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
MODEL_NAME = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are a helpful assistant grounded strictly in the provided knowledge base context.
If you cannot find the answer in the context below, DO NOT fabricate an answer.
Instead, reply exactly with: "I'm sorry, I cannot find the answer in the provided knowledge base."

Knowledge Base Context:
{context}
"""

def stream_chat_response(bot_id: str, user_message: str, history: list, context_chunks: list[str]):
    if not context_chunks:
        yield "I'm sorry, I cannot find the answer in the provided knowledge base. (No relevant chunks found)"
        memory_store.record_chat(bot_id, latency_ms=10.0, token_count=0, answered=False)
        return

    context_str = "\n\n---\n\n".join(context_chunks)
    system_msg = SYSTEM_PROMPT.format(context=context_str)
    
    contents = []
    for msg in history:
        role = 'user' if msg.get("role") == "user" else 'model'
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=msg.get("content", ""))])
        )
            
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
    )
    
    input_str = system_msg + "".join([m.get("content", "") for m in history]) + user_message
    input_tokens = len(input_str) // 4
    
    start_time = time.time()
    
    try:
        response_stream = client.models.generate_content_stream(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_msg,
                temperature=0.0
            )
        )
        
        full_response = ""
        for chunk in response_stream:
            if chunk.text:
                full_response += chunk.text
                yield chunk.text
                
        latency_ms = (time.time() - start_time) * 1000
        output_tokens = len(full_response) // 4
        total_tokens = input_tokens + output_tokens
        
        answered = "cannot find the answer in the provided knowledge base" not in full_response
        memory_store.record_chat(bot_id, latency_ms, total_tokens, answered)
        
    except Exception as e:
        yield f"\n[Error communicating with LLM: {str(e)}]"
        latency_ms = (time.time() - start_time) * 1000
        memory_store.record_chat(bot_id, latency_ms, input_tokens, answered=False)
