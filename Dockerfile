FROM python:3.13

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

EXPOSE 8000

RUN useradd app
USER app

CMD ["python", "-m", "fastapi", "run", "./src/main.py"]
