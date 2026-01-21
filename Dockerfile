FROM python:3.13

COPY requirements.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt
RUN apt update && apt-get install -y chromium libnss3 libatk-bridge2.0-0 \
libcups2 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libxkbcommon0 \
libpango-1.0-0 libcairo2 libasound2 xvfb
RUN kaleido_get_chrome -i -1

ENV BROWSER_PATH=/usr/local/lib/python3.13/site-packages/choreographer/cli/browser_exe/chrome-linux64/chrome

COPY src ./src

EXPOSE 80

RUN useradd app
USER app

CMD ["fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80", "--proxy-headers"]
