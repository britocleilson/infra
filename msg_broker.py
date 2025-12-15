import time
import psutil
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

MSG_POD_NAME = os.getenv('MSG_POD_NAME', 'msg-pod')
messages = []

@app.route('/health')
def health():
    return {
        'status': 'healthy',
        'message_count': len(messages),
        'pod': MSG_POD_NAME
    }

@app.route('/receive', methods=['POST'])
def receive_message():
    """Recebe mensagens dos outros pods"""
    data = request.json
    messages.append({
        'timestamp': time.time(),
        'from': data.get('from'),
        'cpu_usage': data.get('cpu_usage'),
        'data': data
    })
    return {'status': 'received', 'total_messages': len(messages)}

@app.route('/stats')
def stats():
    """Estatísticas de mensagens"""
    cpu_usages = [msg['cpu_usage'] for msg in messages[-10:] if 'cpu_usage' in msg]
    return {
        'total_messages': len(messages),
        'avg_cpu_usage': sum(cpu_usages)/len(cpu_usages) if cpu_usages else 0,
        'pod': MSG_POD_NAME
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
