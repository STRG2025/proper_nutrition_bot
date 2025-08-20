from pydantic import BaseModel
from datetime import datetime

class Users(BaseModel):
    user_id: int
    gender: str = "unknown"
    age: int | None = None
    weight: int | None = None
    height: int | None = None
    goal: str | None = None
    calories_norm: int = 0
    protein_norm: int = 0
    fat_norm: int = 0
    carbs_norm: int = 0
    registration_date: datetime

class food_entries(BaseModel):
    id: int
    user_id: int
    food_name: str 
    calories: int
    protein: int
    fat: int 
    carbs: int 
    quantity: float
    unit: str
    date: datetime


