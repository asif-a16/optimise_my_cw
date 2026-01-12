from fastapi import FastAPI
from pydantic import BaseModel
# from typing import List, Optional

app = FastAPI()

class ScheduleRequest(BaseModel):
    coursework_name: str
    estimated_hours: int
    deadline: str

@app.get("/test")
def testing():
    return { "Hello": "World" }

@app.get("/test2")
def testing2():
    return { "Matthew": "Decesare" }

def main():
    print("Hello, world!")

if __name__ == "__main__":
    main()
