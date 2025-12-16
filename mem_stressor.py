import time
import psutil
import threading
import gc
import os
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Memory Stressor")

MEM_POD_NAME = os.getenv('MEM_POD_NAME', 'mem-service')

memory_data = []

def memory_stress(size_mb: int = 100):
    global memory_data
    while True:
        try:
            memory_data = [b'x' * 1024 * 1024 for _ in range(size_mb)]
            gc.collect()
        except: pass
        time.sleep(2)

@app.get("/health")
async def health():
    memory = psutil.virtual_memory()
    return {
        "status": "healthy",
        "memory_percent": round(memory.percent, 1),
        "memory_used_mb": round(memory.used / 1024 / 1024, 1),
        "pod": MEM_POD_NAME
    }

@app.post("/mem/{size_mb}")
async def stress_memory(size_mb: int):
    if size_mb < 1 or size_mb > 1000:
        return {"error": "size_mb 1-1000MB"}, 400
    threading.Thread(target=memory_stress, args=(size_mb,), daemon=True).start()
    return {"status": "mem_stress_started", "size_mb": size_mb}
