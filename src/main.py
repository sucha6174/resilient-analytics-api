from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from datetime import datetime
from typing import List
import redis
import os
import json
import random
import time



app = FastAPI()
 
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)


RATE_LIMIT = 5          # requests
WINDOW_SECONDS = 60     # per minute

def is_rate_limited(client_ip: str):
    key = f"rate_limit:{client_ip}"

    current = redis_client.incr(key)

    if current == 1:
        redis_client.expire(key, WINDOW_SECONDS)

    if current > RATE_LIMIT:
        return True

    return False

# 📦 Data model
class Metric(BaseModel):
    timestamp: datetime
    value: float
    type: str

# 🧠 In-memory storage
metrics_db: List[Metric] = []

class CircuitBreaker:
    def __init__(self, failure_threshold=3, reset_timeout=10):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"

    def call(self, func):

        if self.state == "OPEN":
            if time.time() > self.last_failure_time + self.reset_timeout:
                self.state = "HALF_OPEN"
            else:
                raise Exception("Circuit OPEN")

        try:
            result = func()
            self.failure_count = 0
            self.state = "CLOSED"
            return result

        except Exception:
            self.failure_count += 1
            self.last_failure_time = time.time()

            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"

            raise

def unstable_external_call():
    if random.random() < 0.5:
        raise Exception("External service failure")
    return {"external_data": "success"}
breaker = CircuitBreaker()


@app.get("/")
async def root():
    return {"message": "Analytics API is running"}

@app.get("/health")
async def health():
    try:
        redis_client.ping()
        return {"status": "ok"}
    except:
        return {"status": "redis disconnected"}




# ✅ POST endpoint
@app.post("/api/metrics", status_code=201)
async def create_metric(metric: Metric, request: Request):

    client_ip = request.client.host

    if is_rate_limited(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later."
        )

    metrics_db.append(metric)
    return {"message": "Metric received"}

@app.get("/api/metrics/summary")
async def get_summary(type: str):

    cache_key = f"summary:{type}"

    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    filtered = [m.value for m in metrics_db if m.type == type]

    if not filtered:
        raise HTTPException(status_code=404, detail="No metrics found")

    avg = sum(filtered) / len(filtered)

    result = {
        "type": type,
        "average_value": avg,
        "count": len(filtered)
    }

    redis_client.setex(cache_key, 60, json.dumps(result))


    return result

@app.get("/api/external-data")
async def get_external_data():
    try:
        return breaker.call(unstable_external_call)
    except:
        return {"fallback": "Service unavailable, using fallback"}


   

