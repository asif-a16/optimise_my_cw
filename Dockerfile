# Use a slim version to reduce bloat, but 3.13 is fine
FROM python:3.13-slim

# 1. Install system dependencies
# Added 'libnss3' and 'libatk1.0-0' which are common missing links
RUN apt-get update && apt-get install -y \
    chromium \
    libnss3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libxkbcommon0 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# 2. Setup user and working directory first
RUN useradd -m app
WORKDIR /app

# 3. Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Handle Kaleido/Choreographer Setup
# Ensure the non-root user 'app' owns the browser execution folder
RUN mkdir -p /home/app/.cache && chown -R app:app /home/app

# 5. Environment Variables
# Crucial: Tell the browser to run without a sandbox
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROME_PATH=/usr/bin/chromium
ENV KALEIDO_EXECUTABLE=/usr/bin/chromium
ENV PYTHONUNBUFFERED=1

COPY src ./src
COPY public ./public

# Set ownership to the app user for the entire directory
RUN chown -R app:app /app
USER app

# 6. Command
# Use xvfb-run to provide a virtual display buffer if headless mode fails
CMD ["fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80"]
