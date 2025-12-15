import time
import multiprocessing
import psutil
import requests
import threading
from flask import Flask
import os

app = Flask(__name__)

CPU_POD_NAME = os.getenv('CPU_POD_NAME', 'cpu-pod')
MEM_POD_NAME = os.getenv('MEM_POD_NAME', 'mem-pod')
MSG_POD_NAME = os.getenv('MSG_POD_NAME', 'msg-pod')

def cpu_stress(intensity=0.8):
    """Gera carga de CPU controlada"""
    while True:
        start = time.time()
        while time.time() - start < 1.0:
            _ = sum(i * i for i in range(1000000))
        time.sleep(0.1)

@app.route('/health')
def health():
    return {'status': 'healthy', 'cpu': psutil.cpu_percent(), 'pod': CPU_POD_NAME}

@app.route('/cpu/<intensity>')
def stress_cpu(intensity):
    """Endpoint para estressar CPU"""
    try:
        intensity = float(intensity)
        threading.Thread(target=cpu_stress, args=(intensity,), daemon=True).start()
        return {'status': 'cpu_stress_started', 'intensity': intensity}
    except:
        return {'error': 'invalid_intensity'}, 400

@app.route('/send_msg')
def send_message():
    """Envia mensagem para pod de mensagens"""
    try:
        resp = requests.post(f'http://{MSG_POD_NAME}:8080/receive',
                           json={'from': CPU_POD_NAME, 'cpu_usage': psutil.cpu_percent()},
                           timeout=5)
        return {'status': 'msg_sent', 'response': resp.json()}
    except Exception as e:
        return {'error': str(e)}, 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
