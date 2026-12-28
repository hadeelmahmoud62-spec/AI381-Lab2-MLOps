# Single-container Option B image. The model is downloaded at build time.
FROM ollama/ollama:latest
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip3 install --break-system-packages --no-cache-dir -r requirements.txt
COPY . .
ENV OLLAMA_MODEL=qwen2.5:3b OLLAMA_URL=http://127.0.0.1:11434 PYTHONPATH=/app
RUN (ollama serve >/tmp/ollama-build.log 2>&1 & echo $! >/tmp/ollama.pid) \
 && for i in $(seq 1 60); do curl -fsS http://127.0.0.1:11434/api/tags >/dev/null && break || sleep 2; done \
 && ollama pull qwen2.5:3b \
 && kill "$(cat /tmp/ollama.pid)" || true
EXPOSE 8001
COPY start-container.sh /start-container.sh
RUN chmod +x /start-container.sh
ENTRYPOINT ["/start-container.sh"]
