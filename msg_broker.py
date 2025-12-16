import time
from fastapi import FastAPI
from pydantic import BaseModel
import os

app = FastAPI(title="Message Broker")

MSG_POD_NAME = os.getenv('MSG_POD_NAME', 'msg-service')
messages = []

class Message(BaseModel):
    from_pod: str
    cpu_usage: float | None = None

@app.get("/health")
async def health():
    return {"status": "healthy", "message_count": len(messages), "pod": MSG_POD_NAME}

@app.post("/receive")
async def receive_message(msg: Message):
    messages.append({"timestamp": time.time(), "from": msg.from_pod, "cpu_usage": msg.cpu_usage})
    return {"status": "received", "total_messages": len(messages)}

@app.get("/stats")
async def stats():
    recent = messages[-10:]
    cpu_usages = [m.get("cpu_usage", 0) for m in recent]
    avg_cpu = sum(cpu_usages) / len(cpu_usages) if cpu_usages else 0
    return {"total_messages": len(messages), "avg_cpu_usage": round(avg_cpu, 2)}
