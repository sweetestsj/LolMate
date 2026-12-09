# Stage 1: Build static React + TypeScript + Tailwind UI
FROM node:22-alpine AS frontend-builder
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Minimal Python 3.12 runtime serving API + built static UI
FROM python:3.12-slim AS runtime
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LOLMATE_HOST=0.0.0.0 \
    LOLMATE_PORT=8765 \
    LOLMATE_FRONTEND_DIST_DIR=/app/frontend/dist

COPY backend/pyproject.toml ./backend/
COPY backend/lolmate ./backend/lolmate
RUN pip install --no-cache-dir ./backend

COPY --from=frontend-builder /build/frontend/dist ./frontend/dist

RUN useradd --create-home --shell /bin/sh lolmate \
    && chown -R lolmate:lolmate /app
USER lolmate

EXPOSE 8765

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/health', timeout=2)"

CMD ["uvicorn", "lolmate.main:app", "--host", "0.0.0.0", "--port", "8765"]
