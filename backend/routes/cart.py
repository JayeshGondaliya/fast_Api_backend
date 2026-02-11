from fastapi import Path
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from models.cart import Cart
from bson import ObjectId
from config.db import connect_db
from fastapi import APIRouter, HTTPException
router = APIRouter()
db = connect_db()
cart_collection = db["Cart"]
user_collection = db["user"]
product_collection = db["product"]

router = APIRouter()


@router.post("/addToCart")
async def add_to_cart(req: Request, res: Response):
    user_id = req.cookies.get("user_id")

    try:
        if not user_id:
            raise HTTPException(status_code=401, detail="User not logged in")

        data = await req.json()
        product_id = data["product_id"]
        quantity = data.get("quantity", 1)

        if not product_id:
            raise HTTPException(status_code=400, detail="Product ID required")

        product = await product_collection.find_one(
            {"_id": ObjectId(product_id)}
        )

        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        cart = await cart_collection.find_one(
            {"user_id": ObjectId(user_id)}
        )

        subtotal = product["price"] * quantity

        if not cart:
            new_cart = {
                "user_id": ObjectId(user_id),
                "items": [
                    {
                        "product_id": ObjectId(product_id),
                        "quantity": quantity,
                        "price_snapshot": product["price"],
                        "subtotal": subtotal
                    }
                ],
                "total_items": quantity,
                "total_amount": subtotal,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            await cart_collection.insert_one(new_cart)
            return {"message": "Product added to new cart"}

        product_found = False

        for item in cart["items"]:
            if str(item["product_id"]) == product_id:
                item["quantity"] += quantity
                item["subtotal"] = item["quantity"] * item["price_snapshot"]
                product_found = True
                break

        if not product_found:
            cart["items"].append({
                "product_id": ObjectId(product_id),
                "quantity": quantity,
                "price_snapshot": product["price"],
                "subtotal": subtotal
            })

        total_items = sum(item["quantity"] for item in cart["items"])
        total_amount = sum(item["subtotal"] for item in cart["items"])

        await cart_collection.update_one(
            {"user_id": ObjectId(user_id)},
            {
                "$set": {
                    "items": cart["items"],
                    "total_items": total_items,
                    "total_amount": total_amount,
                    "updated_at": datetime.utcnow()
                }
            }
        )

        return {"message": "Cart updated successfully"}
    except Exception as e:
        print("add to cart errror:", e)


@router.get("/my-cart")
async def get_my_cart(req: Request):
    user_id = req.cookies.get("user_id")

    if not user_id:
        raise HTTPException(status_code=401, detail="User not authorised")

    try:
        cart = await cart_collection.find_one({"user_id": ObjectId(user_id)})

        if not cart:
            return {"message": "Cart is empty"}

        # Convert ObjectId to string
        cart["_id"] = str(cart["_id"])
        cart["user_id"] = str(cart["user_id"])

        for item in cart["items"]:
            item["product_id"] = str(item["product_id"])

        return {
            "message": "Cart fetched successfully",
            "data": cart
        }

    except Exception as e:
        print("Get My Cart Error:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.delete("/clear")
async def clear_cart(req: Request):
    try:
        user_id = req.cookies.get("user_id")

        await cart_collection.delete_one({"user_id": ObjectId(user_id)})

        return {"message": "Cart cleared"}
    except Exception as e:
        print("clear cart error:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.put("/update-quantity")
async def update_quantity(req: Request):
    user_id = req.cookies.get("user_id")
    data = await req.json()

    product_id = data["product_id"]
    quantity = data["quantity"]
    try:
        cart = await cart_collection.find_one({"user_id": ObjectId(user_id)})

        if not cart:
            raise HTTPException(status_code=404, detail="Cart not found")

        for item in cart["items"]:
            if str(item["product_id"]) == product_id:
                item["quantity"] = quantity
                item["subtotal"] = quantity * item["price_snapshot"]

        total_items = sum(i["quantity"] for i in cart["items"])
        total_amount = sum(i["subtotal"] for i in cart["items"])

        await cart_collection.update_one(
            {"user_id": ObjectId(user_id)},
            {"$set": {
                "items": cart["items"],
                "total_items": total_items,
                "total_amount": total_amount,
                "updated_at": datetime.utcnow()
            }}
        )

        return {"message": "Quantity updated"}
    except Exception as e:
        print("update quantity Error:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.delete("/delete-product/{product_id}")
async def delete_product(product_id, req: Request, res: Response):
    user_id = req.cookies.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=400, detail="user not authorised or not login")

    try:
        cart = await cart_collection.find_one(
            {"user_id": ObjectId(user_id)}
        )

        if not cart:
            raise HTTPException(status_code=404, detail="Cart not found")
        cart["items"] = [
            item for item in cart["items"]
            if str(item["product_id"]) != product_id
        ]
        total_items = sum(item["quantity"] for item in cart["items"])
        total_amount = sum(item["subtotal"] for item in cart["items"])

        await cart_collection.update_one(
            {"user_id": ObjectId(user_id)},
            {
             "$set": {
                 "items": cart["items"],
                "total_items": total_items,
                "total_amount": total_amount,
                "updated_at": datetime.utcnow()
            }
        }
    )

        return {"message": "Product removed from cart"}
    except Exception as e:
        print("delete product error:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")
