from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routers import auth, cart, orders, products

class NoCacheStaticFiles(StaticFiles):
    """Serves the frontend, but tells the browser to re-check for changes every time."""
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response

app = FastAPI(title="My Toy Shop")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)

# Serve the web page from the "frontend" folder at /shop/
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/shop", NoCacheStaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


@app.get("/")
def home():
    return {"message": "Hello, welcome to my shop!"}