import redis, json, os
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
r = redis.from_url(REDIS_URL, decode_responses=True)

class ProgressTracker:
    def __init__(self, task_id: str):
        self.task_key = f"progress:{task_id}"

    def update(self, percent: float, status: str = None):
        payload = {"progress": float(percent)}
        if status:
            payload["status"] = status
        r.set(self.task_key, json.dumps(payload))

    def get(self):
        v = r.get(self.task_key)
        if not v:
            return {"progress": 0, "status": "pending"}
        return json.loads(v)
