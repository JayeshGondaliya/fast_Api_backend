from fastapi import APIRouter, Request, Response, HTTPException
from models.product import Product
from config.db import connect_db
from bson import ObjectId
router = APIRouter()
db = connect_db()
product_collection = db["product"]


@router.post("/addProduct")
async def addProduct(product: Product):

    try:
        product_dict = product.dict()

        exists_product = await product_collection.find_one({"Pname": product.Pname})
        if exists_product:
            return {"message": "Product alredy exists:", "data": None}

        await product_collection.insert_one(product_dict)

        product_dict["_id"] = str(product_dict["_id"])
        return {"message": "Product added successfully", "data": product_dict}

    except Exception as e:
        print(e)


@router.get("/getAllProduct")
async def getAllProduct():
    try:
        product = []
        products_cursor = product_collection.find({})
        async for p in products_cursor:
            p["_id"] = str(p["_id"])
            product.append(p)
        if not product:
            return {"message": "Not Any Product"}

        return {"message": "ok", "data": product}
    except Exception as e:
        print("get All product exception :", e)


@router.put("/update-product/{pid}")
async def update_product(pid, req: Request):
    try:
        check_product = await product_collection.find_one({"_id": ObjectId(pid)})

        if not check_product:
            raise HTTPException(status_code=404, detail="Product Not Found")

        data = await req.json()

        update_data = {
            "Pname": data.get("Pname"),
            "price": data.get("price"),
            "description": data.get("description"),
            "category": data.get("category"),
            "brand": data.get("brand"),
            "stock": data.get("stock"),
            "rating": data.get("rating"),
        }
        await product_collection.update_one({"_id": ObjectId(pid)}, {"$set": update_data})
        return {"message": "Product Updated Successfully", "data": update_data}
    except Exception as e:
        print("update Product exception:", e)


@router.delete("/delete-product/{pid}")
async def delete_Product(pid, req: Request):
    try:
        check_exists = await product_collection.find_one({"_id": ObjectId(pid)})
        if not check_exists:
            return HTTPException(status_code=404, detail="Product Not Found")

        await product_collection.delete_one({"_id": ObjectId(pid)})
        return {"message": "Product Delete Successfully"}
    except Exception as e:
        print("product delete exception:", e)
