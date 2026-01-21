FROM python:3.13

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt
RUN plotly_get_chrome

ENV BROWSER_PATH=/usr/local/lib/python3.13/site-packages/choreographer/cli/browser_exe/chrome-linux64/chrome

COPY src ./src

EXPOSE 80

RUN useradd app
USER app

CMD ["fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80", "--proxy-headers"]
