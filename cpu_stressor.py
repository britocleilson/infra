import time
import psutil
import threading
import os
from fastapi import FastAPI
from pydantic import BaseModel
import httpx

app = FastAPI(title="CPU Stressor")

CPU_POD_NAME = os.getenv('CPU_POD_NAME', 'cpu-service')
MSG_POD_NAME = os.getenv('MSG_POD_NAME', 'msg-service')

class Message(BaseModel):
    from_pod: str
    cpu_usage: float

def cpu_stress(intensity: float = 0.8):
    while True:
        start = time.time()
        while time.time() - start < 1.0:
            _ = sum(i * i for i in range(1000000))
        time.sleep(0.1)

@app.get("/health")
async def health():
    return {"status": "healthy", "cpu_percent": psutil.cpu_percent(interval=0.1), "pod": CPU_POD_NAME}

@app.post("/cpu/{intensity}")
async def stress_cpu(intensity: float):
    if not 0 <= intensity <= 1:
        return {"error": "intensity 0.0-1.0"}, 400
    threading.Thread(target=cpu_stress, args=(intensity,), daemon=True).start()
    return {"status": "cpu_stress_started", "intensity": intensity}

@app.get("/send_msg")
async def send_message():
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.post(f"http://{MSG_POD_NAME}:8080/receive",
                                   json={"from": CPU_POD_NAME, "cpu_usage": psutil.cpu_percent()})
        return {"status": "msg_sent", "response": resp.json()}
    except Exception as e:
        return {"error": str(e)}, 500
