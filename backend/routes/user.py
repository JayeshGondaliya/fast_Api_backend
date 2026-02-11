from models.user import User
from config.db import connect_db
from fastapi import APIRouter, Request, Response, HTTPException
from bson import ObjectId
import bcrypt
router = APIRouter()

db = connect_db()
user_collection = db["user"]


@router.post("/register")
async def register(req: Request, res: Response):
    try:
        data = await req.json()

        if "name" not in data or "email" not in data or "password" not in data:
            raise HTTPException(
                status_code=400, detail="All fields are required")

        existing_user = await user_collection.find_one({"email": data["email"]})
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")

        hashed_password = bcrypt.hashpw(
            data["password"].encode("utf-8"),
            bcrypt.gensalt()
        )

        user_data = {
            "name": data["name"],
            "email": data["email"],
            "password": hashed_password.decode("utf-8")
        }

        await user_collection.insert_one(user_data)

        res.status_code = 201
        return {"message": "User registered successfully"}

    except Exception as e:
        print("Register error:", e)
        raise e


@router.post("/login")
async def login(req: Request, res: Response):
    try:
        data = await req.json()

        if "email" not in data or "password" not in data:
            raise HTTPException(
                status_code=400, detail="Email and password required")

        user = await user_collection.find_one({"email": data["email"]})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        is_password_correct = bcrypt.checkpw(
            data["password"].encode("utf-8"),
            user["password"].encode("utf-8")
        )

        if not is_password_correct:
            raise HTTPException(status_code=400, detail="Invalid password")

        res.set_cookie(
            key="user_id",
            value=str(user["_id"]),
            httponly=True,
            max_age=3600
        )

        return {"message": "Login successful"}

    except Exception as e:
        print("Login error:", e)
        raise e


@router.get("/profile")
async def myProfile(req: Request, res: Response):
    user_id = req.cookies.get("user_id")

    if not user_id:
        res.status_code = 400
        return {"message": "user not login"}

    user = await user_collection.find_one({"_id": ObjectId(user_id)}, {"password": 0})
    if not user:
        res.status_code = 400
        return {"message": "user not found"}

    user["_id"] = str(user["_id"])

    return {"message": "ok", "data": user}


@router.post("/logout")
async def logout(req: Request, res: Response):
    user_id = req.cookies.get("user_id")

    if not user_id:
        raise HTTPException(status_code=400, detail="user already logout")
    try:
        current_user = await user_collection.find_one({"_id": ObjectId(user_id)})
        current_user["_id"] = str(current_user["_id"])
        res.delete_cookie("user_id")
        return {"message": "user logout successfully", "data": current_user}
    except Exception as e:
        print("logout exception ", e)
        raise e


# update profile
@router.put("/update-profile")
async def update_profile(req: Request, res: Response):
    try:
        user_id = req.cookies.get("user_id")
        data = await req.json()

        if not user_id:
            raise HTTPException(status_code=400, detail="unauthorised")

        if "name" not in data or "email" not in data:
            raise HTTPException(
                status_code=400, detail="Name and Email compulsory")

        updated_data = {
            "name": data["name"],
            "email": data["email"]
        }

        result = await user_collection.update_one({"_id": ObjectId(user_id)}, {"$set": updated_data})
        if result.matched_count == 0:
            raise HTTPException(status_code=400, detail="user not found")
        print("result", result)
        updated_user = await user_collection.find_one({"_id": ObjectId(user_id)})
        updated_user["_id"] = str(updated_user["_id"])
        return {"message": "profile updated successfully:", "data": updated_user}

    except Exception as e:
        print("updated profile exception:", e)


#forgot password
@router.post("/forgot-password")
async def forgot_password(req:Request,res:Response):
    data=await req.json()
    try:
        if "email" not in data:
            raise HTTPException(status_code=400,detail="please enter email")
        
        user_id=req.cookies.get("user_id")
        exists_user=await user_collection.find_one({"_id":ObjectId(user_id)})
        if not exists_user:
            raise HTTPException(status_code=404,detail="user not found, Please Login")
        
        
    except Exception as e:
        print("forgot password:",e)
        