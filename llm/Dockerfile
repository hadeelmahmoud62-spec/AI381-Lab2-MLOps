# Option B: Ollama with qwen2.5:3b baked into one container image.
FROM ollama/ollama:latest
RUN (ollama serve >/tmp/ollama-build.log 2>&1 & echo $! >/tmp/ollama.pid) \
 && for i in $(seq 1 30); do ollama list >/dev/null 2>&1 && break || sleep 2; done \
 && ollama pull qwen2.5:3b \
 && kill "$(cat /tmp/ollama.pid)" || true
EXPOSE 11434
COPY start-container.sh /start-container.sh
RUN chmod +x /start-container.sh
ENTRYPOINT ["/start-container.sh"]
