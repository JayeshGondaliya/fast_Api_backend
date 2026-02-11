from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

app = FastAPI()


def connect_db():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    print("database connected")
    return client["fastApi_project"]
