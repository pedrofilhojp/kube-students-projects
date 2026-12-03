FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# API_HOST e API_PORT vêm do ambiente (docker-compose / ConfigMap)
# --preload: cria as tabelas uma única vez, antes de iniciar os workers
CMD ["sh", "-c", "exec gunicorn --preload --workers 2 --bind ${API_HOST:-0.0.0.0}:${API_PORT:-5000} --access-logfile - app:app"]
