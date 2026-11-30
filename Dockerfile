# One container: the workbench, the assistant, and its embedder together.

# The UI, built to the static assets the API serves.
FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Ubuntu rather than slim Debian: the llama.cpp build fetch.sh pulls is an
# ubuntu-x64 one, and it is the same runtime the office PC will use.
FROM ubuntu:24.04 AS app
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates curl libgomp1 python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /usr/local/bin/

WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend/ ./
# llama.cpp is fetched once at build time; the tuned assistant normally ships
# with the context (see .dockerignore) so the build needs no model download.
# A deployment that has no copy in the context can set MODEL_URL and the same
# step pulls it instead.
ARG MODEL_URL
RUN MODEL_URL="$MODEL_URL" sh ./ai/fetch.sh

COPY --from=ui /ui/dist /app/frontend/dist
COPY start.sh /app/start.sh

# Entries live on a volume; an empty one is seeded on first start.
RUN mkdir -p /data
ENV SWIFTROUTE_DB=/data/swiftroute.db \
    PATH="/app/backend/.venv/bin:$PATH"

# No EXPOSE: the host tells the workbench which port to use, and routing must
# follow that port rather than a number baked into the image.
CMD ["sh", "/app/start.sh"]
