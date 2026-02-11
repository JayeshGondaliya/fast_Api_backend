from fastapi import FastAPI
from config.db import connect_db
from routes.user import router as user_router
from routes.product import router as product_router
from routes.cart import router as cart_router
app = FastAPI()

db = connect_db()
user_collection = db["user"]


# routing
@app.get("/")
def index():
    return "jay mataji"


app.include_router(user_router, prefix="/api/user")
app.include_router(product_router, prefix="/api/product")
app.include_router(cart_router, prefix="/api/cart")
