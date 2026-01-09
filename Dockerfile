FROM python:3.13

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir fastapi[standard]

COPY src ./src

EXPOSE 8000

RUN useradd app
USER app

CMD ["fastapi", "run", "./src/main.py"]
