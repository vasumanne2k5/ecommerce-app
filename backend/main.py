from fastapi import FastAPI

from routers import auth, cart, orders, products

app = FastAPI(title="My Toy Shop")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)


@app.get("/")
def home():
    return {"message": "Hello, welcome to my shop!"}