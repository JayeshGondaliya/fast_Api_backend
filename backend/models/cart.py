from pydantic import BaseModel
from typing import List
from datetime import datetime


class Cart(BaseModel):
    user_id: str
    items: List[dict]
    total_items: int
    total_amount: float
    created_at: datetime
    updated_at: datetime
