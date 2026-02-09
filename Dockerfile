# Use a slim version to reduce bloat, but 3.13 is fine
FROM python:3.13-slim

# Setup user and working directory first
RUN useradd -m app
WORKDIR /app

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONUNBUFFERED=1

COPY src ./src
COPY public ./public

# Set ownership to the app user for the entire directory
RUN chown -R app:app /app
USER app

# Command
CMD ["fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80"]
