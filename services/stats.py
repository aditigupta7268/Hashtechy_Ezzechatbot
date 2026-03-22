from db.memory_store import memory_store

def get_bot_stats(bot_id: str) -> dict:
    stats = memory_store.get_stats(bot_id)
    if not stats:
        return {"error": "Bot ID not found or no stats yet"}
    return stats
