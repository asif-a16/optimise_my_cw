# Use a slim version to reduce bloat, but 3.13 is fine
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

# Setup user and working directory first
RUN useradd -m app
WORKDIR /app

# Install Python requirements
COPY pyproject.toml .
RUN uv sync

ENV PYTHONUNBUFFERED=1

COPY src ./src
COPY public ./public

# Set ownership to the app user for the entire directory
RUN chown -R app:app /app
USER app

CMD ["uv", "run", "fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80"]
