from aiomysql import DictCursor
from .connection import Database
from .models import Users
from typing import Optional, List, Dict


class UserCRUD:
    @staticmethod
    async def create_user(user: Users) -> None:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor(DictCursor) as cur:
                await cur.execute(
                    """INSERT INTO users 
                    (user_id, gender, age, weight, height, goal, 
                    calories_norm, protein_norm, fat_norm, carbs_norm, registration_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    tuple(user.model_dump().values())
                )
                await conn.commit()

    @staticmethod
    async def get_user(user_id: int) -> Optional[Users]:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor(DictCursor) as cur:
                await cur.execute(
                    "SELECT * FROM users WHERE user_id = %s",
                    (user_id,)
                )
                result = await cur.fetchone()
                return Users(**result) if result else None

    @staticmethod
    async def update_user(user_id: int, **kwargs) -> bool:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                valid_columns = ['gender', 'age', 'weight', 'height', 'goal', 'calories_norm', 'protein_norm', 'fat_norm', 'carbs_norm']
                filtered_kwargs = {k: v for k, v in kwargs.items() if k in valid_columns}
                
                if not filtered_kwargs:
                    return False
                    
                set_clause = ", ".join([f"{k} = %s" for k in filtered_kwargs.keys()])
                values = list(filtered_kwargs.values())
                values.append(user_id)
                
                await cur.execute(
                    f"UPDATE users SET {set_clause} WHERE user_id = %s",
                    values
                )
                await conn.commit()
                return cur.rowcount > 0
            
    @staticmethod
    async def add_food_entry(user_id: int, food_name: str, calories: float,
                           protein: float, fat: float, carbs: float,
                           quantity: float, unit: str) -> bool:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """INSERT INTO food_entries 
                    (user_id, food_name, calories, protein, fat, carbs, quantity, unit, date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)""",
                    (user_id, food_name, calories, protein, fat, carbs, quantity, unit)
                )
                await conn.commit()
                return cur.rowcount > 0
    
    @staticmethod
    async def get_today_entries(user_id: int) -> List[Dict]:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor(DictCursor) as cur:
                await cur.execute(
                    """SELECT * FROM food_entries 
                    WHERE user_id = %s AND date = CURRENT_DATE
                    ORDER BY created_at DESC""",
                    (user_id,)
                )
                return await cur.fetchall()
    
    @staticmethod
    async def clear_today_entries(user_id: int) -> bool:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM food_entries WHERE user_id = %s AND date = CURRENT_DATE",
                    (user_id,)
                )
                await conn.commit()
                return cur.rowcount > 0
            
    @staticmethod
    async def get_weekly_stat(user_id: int, responce_date) -> List[Dict]:
        pool = await Database.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor(DictCursor) as cur:
                await cur.execute(
                    "SELECT FROM user_stats"
                )
                return await cur.fetchall()