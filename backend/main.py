from fastapi import FastAPI

from routers import products

app = FastAPI(title="My Toy Shop")

app.include_router(products.router)


@app.get("/")
def home():
    return {"message": "Hello, welcome to my shop!"}