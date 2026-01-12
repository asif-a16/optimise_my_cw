from fastapi import FastAPI

app = FastAPI()

@app.get("/test")
async def testing():
    return { "Hello": "World" }

@app.get("/test2")
async def testing2():
    return { "Matthew": "Decesare" }

def main():
    print("Hello, world!")

if __name__ == "__main__":
    main()
