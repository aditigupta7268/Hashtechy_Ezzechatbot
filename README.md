# EzeeChatBot Backend

This is the core backend API for a mini RAG (Retrieval-Augmented Generation) chatbot. It's built with FastAPI, uses ChromaDB for vector storage, and integrates with OpenAI for generating answers.

## Quick Start

1. **Install the requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your API key:**
   ```bash
   export OPENAI_API_KEY="your-key-here"
   ```
   *(Windows PowerShell: `$env:OPENAI_API_KEY="your-key-here"`)*

3. **Run the API:**
   ```bash
   uvicorn app:app --reload
   ```

## How It Works

**Chunking**
I didn't want to use a basic character splitter because it usually cuts words or sentences in half, which ruins the context before it even gets embedded. The code splits text based on punctuation instead, grouping sentences until it hits around 800 characters. There's also a ~150 character overlap between chunks to keep the context flowing smoothly, especially when things like pronouns are used across chunk boundaries.

**Next Steps / Known Limitations**
Right now, the stats tracker (`memory_store.py`) is just using an in-memory dict. It’s thread-safe and works perfectly for a simple setup, but it won't persist if the server restarts or if we run multiple workers. Eventually, this should be moved to Redis (for quick token counting/rate limits) and something like Postgres for actual persistent stats.

## Endpoints
- `POST /upload`: Scrapes a URL or takes raw text. Handles the embedding and overlapping chunking automatically.
- `POST /chat`: Sends queries to GPT-3.5-turbo. It streams the response back and strictly limits answers to the provided context. Also handles conversation memory.
- `GET /stats`: Gives a rundown of token usage, average latencies, and tracks "unanswered questions" for when the bot falls back.
- **Bot isolation**: Vector searches in ChromaDB are strictly filtered by `bot_id`, so different bots don't cross-contaminate data.
