from typing import List
from pydantic import BaseModel
from datetime import datetime


class Product(BaseModel):
    Pname: str
    price: float
    description: str
    category: str
    brand: str
   # image: List[str]
    stock: int
    rating: float
    created_at: datetime
    updated_at: datetime
