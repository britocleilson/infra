FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY msg_broker.py .
EXPOSE 8080
CMD ["gunicorn", "msg_broker:app", "--bind", "0.0.0.0:8080", "--workers", "1"]
