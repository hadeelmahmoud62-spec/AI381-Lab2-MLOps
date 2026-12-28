# One-container Ollama + Python gateway image for the cloud-size exercise.
FROM ollama/ollama:latest
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip3 install --break-system-packages --no-cache-dir -r requirements.txt
COPY . .
ENV OLLAMA_MODEL=qwen2.5:3b OLLAMA_URL=http://127.0.0.1:11434 PYTHONPATH=/app
EXPOSE 8001
COPY start-container.sh /start-container.sh
RUN chmod +x /start-container.sh
ENTRYPOINT ["/start-container.sh"]
