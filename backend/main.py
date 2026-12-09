from fastapi import FastAPI

app = FastAPI(title="My Toy Shop")

@app.get("/")
def home():
    return {"message": "Hello, welcome to my shop!"}