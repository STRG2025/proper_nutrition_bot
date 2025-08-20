import aiohttp
import logging
from typing import Dict, Optional
from config.edamam import edamam_api_id, edamam_api_key, edamam_api_url

logger = logging.getLogger(__name__)

class EdamamService:

    BASE_URL = edamam_api_url
    APP_ID = edamam_api_id
    APP_KEY = edamam_api_key

    @classmethod
    async def get_nutrition_data(cls, ingredient: str, quantity: float, unit: str) -> Optional[Dict]:
        try:
            params = {
                'app_id': cls.APP_ID,
                'app_key': cls.APP_KEY,
                'ingr': f"{quantity} {unit} {ingredient}",
                'nutrition-type': 'cooking'
            }
            
            logger.info(f"Edamam GET request to: {cls.BASE_URL}")
            logger.info(f"Request params: {params}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(cls.BASE_URL, params=params) as response:
                    logger.info(f"Response status: {response.status}")
                    
                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"❌ API Error {response.status}: {error_text}")
                        return None
                    
                    return await response.json()
                    
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None

    @staticmethod
    def parse_nutrition_data(data: Dict) -> Optional[Dict]:
        try:
            if not data or 'hints' not in data or not data['hints']:
                return None
                
            food = data['hints'][0]['food']
            nutrients = food.get('nutrients', {})
            
            return {
                'calories': nutrients.get('ENERC_KCAL', 0),
                'protein': nutrients.get('PROCNT', 0),
                'fat': nutrients.get('FAT', 0),
                'carbs': nutrients.get('CHOCDF', 0)
            }
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return None