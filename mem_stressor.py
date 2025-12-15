import time
import psutil
import requests
import threading
from flask import Flask
import os
import gc

app = Flask(__name__)

MEM_POD_NAME = os.getenv('MEM_POD_NAME', 'mem-pod')
CPU_POD_NAME = os.getenv('CPU_POD_NAME', 'cpu-pod')
MSG_POD_NAME = os.getenv('MSG_POD_NAME', 'msg-pod')

memory_data = []

def memory_stress(size_mb=100):
    """Consumo controlado de memória"""
    global memory_data
    while True:
        memory_data = [b'x' * 1024 * 1024 for _ in range(size_mb)]
        gc.collect()
        time.sleep(2)

@app.route('/health')
def health():
    memory = psutil.virtual_memory()
    return {
        'status': 'healthy',
        'memory_percent': memory.percent,
        'memory_used_mb': memory.used // 1024 // 1024,
        'pod': MEM_POD_NAME
    }

@app.route('/mem/<size_mb>')
def stress_memory(size_mb):
    """Endpoint para estressar memória"""
    try:
        size_mb = int(size_mb)
        threading.Thread(target=memory_stress, args=(size_mb,), daemon=True).start()
        return {'status': 'mem_stress_started', 'size_mb': size_mb}
    except:
        return {'error': 'invalid_size'}, 400

@app.route('/receive_msg')
def receive_message():
    """Recebe mensagem do pod CPU"""
    try:
        resp = requests.get(f'http://{CPU_POD_NAME}:8080/health', timeout=5)
        cpu_data = resp.json()
        return {'status': 'msg_received', 'cpu_data': cpu_data}
    except Exception as e:
        return {'error': str(e)}, 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
