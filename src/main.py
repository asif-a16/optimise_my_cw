from fastapi import FastAPI

app = FastAPI()

@app.get("/test")
async def testing():
    return { "Hello": "World" }

def main():
    print("Hello, world!")

if __name__ == "__main__":
    main()
