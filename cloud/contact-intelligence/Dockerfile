FROM node:22-bookworm-slim AS node_runtime
FROM python:3.12-slim-bookworm
COPY --from=node_runtime /usr/local/ /usr/local/
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
RUN npm install -g openenrich@0.1.0
RUN pip install --no-cache-dir 'mcp>=1.12,<2' 'httpx>=0.27,<1' \
    'git+https://github.com/Sebastianrodaaa/open-hunter.git'
RUN useradd --create-home --uid 10001 contact
WORKDIR /app
COPY server.py /app/server.py
USER contact
EXPOSE 8000
CMD ["python", "/app/server.py"]
