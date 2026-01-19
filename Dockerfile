FROM python:3.13

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y chromium

COPY src ./src

EXPOSE 80

RUN useradd app
USER app

CMD ["fastapi", "run", "./src/main.py", "--host", "0.0.0.0", "--port", "80", "--proxy-headers"]
