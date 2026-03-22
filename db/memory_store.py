import threading

class MemoryStore:
    def __init__(self):
        self.lock = threading.RLock()
        self.stats = {}
        
    def init_bot(self, bot_id: str):
        with self.lock:
            if bot_id not in self.stats:
                self.stats[bot_id] = {
                    "total_messages_served": 0,
                    "sum_latency_ms": 0.0,
                    "total_tokens": 0,
                    "unanswered_questions": 0
                }
                
    def record_chat(self, bot_id: str, latency_ms: float, token_count: int, answered: bool):
        with self.lock:
            self.init_bot(bot_id)
            st = self.stats[bot_id]
            st["total_messages_served"] += 1
            st["sum_latency_ms"] += latency_ms
            st["total_tokens"] += token_count
            if not answered:
                st["unanswered_questions"] += 1
                
    def get_stats(self, bot_id: str):
        with self.lock:
            if bot_id not in self.stats:
                return None
            st = self.stats[bot_id]
            avg_latency = st["sum_latency_ms"] / st["total_messages_served"] if st["total_messages_served"] > 0 else 0
            
            # Rough estimate for token cost
            cost_usd = (st["total_tokens"] / 1000) * 0.0015
            
            return {
                "bot_id": bot_id,
                "total_messages_served": st["total_messages_served"],
                "average_response_latency_ms": round(avg_latency, 2),
                "estimated_token_cost_usd": round(cost_usd, 6),
                "unanswered_questions": st["unanswered_questions"]
            }

memory_store = MemoryStore()
