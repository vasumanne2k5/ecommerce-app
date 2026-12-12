from fastapi import FastAPI

from routers import auth, products

app = FastAPI(title="My Toy Shop")

app.include_router(auth.router)
app.include_router(products.router)


@app.get("/")
def home():
    return {"message": "Hello, welcome to my shop!"}