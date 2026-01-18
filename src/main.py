from fastapi import FastAPI
from src.models import ScheduleRequest

app = FastAPI()

@app.post("/schedule", status_code=200)
def create_schedule(request: ScheduleRequest):
    print(f"Received request: {request}"
          f" with {len(request.courseworks)} courseworks.")
    return { 
        "message": "Data validation passed, scheduling in process..",
        "data_summary": {
            "task_count": len(request.courseworks),
            "config": request.config.model_dump()
        }
    }
   
@app.get("/test")
def testing():
    return { "Hello": "World" }

# @app.get("/test2")
# def testing2():
#     return { "Matthew": "Decesare" }

def main():
    print("Hello, world!")

if __name__ == "__main__":
    main()
