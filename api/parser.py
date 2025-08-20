import re

# Словарь перевода русских названий в английские
FOOD_TRANSLATIONS = {
    'яйцо': 'egg', 'яйца': 'eggs', 'яиц': 'eggs',
    'молоко': 'milk', 'молока': 'milk',
    'курица': 'chicken', 'куриная': 'chicken', 'куриной': 'chicken',
    'грудка': 'breast', 'грудку': 'breast', 'грудки': 'breast',
    'рис': 'rice', 'риса': 'rice',
    'овсянка': 'oatmeal', 'овсяной': 'oatmeal',
    'творог': 'cottage cheese', 'творога': 'cottage cheese',
    'банан': 'banana', 'банана': 'banana', 'бананов': 'bananas',
    'яблоко': 'apple', 'яблока': 'apple', 'яблок': 'apples',
    'помидор': 'tomato', 'помидора': 'tomato', 'помидоров': 'tomatoes',
    'огурец': 'cucumber', 'огурца': 'cucumber', 'огурцов': 'cucumbers',
    'хлеб': 'bread', 'хлеба': 'bread',
    'сыр': 'cheese', 'сыра': 'cheese',
    'масло': 'butter', 'масла': 'butter',
    'вода': 'water', 'воды': 'water',
    'кофе': 'coffee',
    'чай': 'tea',
    'сахар': 'sugar', 'сахара': 'sugar',
    'соль': 'salt', 'соли': 'salt',
    'перец': 'pepper', 'перца': 'pepper'
}

# Словарь единиц измерения
UNIT_TRANSLATIONS = {
    'г': 'g', 'грамм': 'g', 'граммов': 'g', 'грамма': 'g',
    'мл': 'ml', 'миллилитр': 'ml', 'миллилитров': 'ml', 'миллилитра': 'ml',
    'шт': 'piece', 'штук': 'piece', 'штуки': 'piece', 'штука': 'piece',
    'ст.л.': 'tbsp', 'столовая': 'tbsp', 'столовых': 'tbsp', 'столовой': 'tbsp',
    'ч.л.': 'tsp', 'чайная': 'tsp', 'чайных': 'tsp', 'чайной': 'tsp',
    'кг': 'kg', 'литр': 'l', 'л': 'l'
}

def translate_to_english(text: str) -> str:
    """Переводит русские названия продуктов и единиц в английские"""
    words = text.lower().split()
    translated_words = []
    
    for word in words:
        # Пробуем перевести продукт
        translated = FOOD_TRANSLATIONS.get(word, word)
        # Пробуем перевести единицу измерения
        translated = UNIT_TRANSLATIONS.get(translated, translated)
        translated_words.append(translated)
    
    return ' '.join(translated_words)

def parse_food_input(text: str):
    """Парсит ввод пользователя и переводит в английский для API"""
    # Удаляем лишние пробелы
    text = text.strip()
    
    # Регулярное выражение для парсинга
    pattern = r'(.+?)\s+(\d+\.?\d*)\s*([а-яa-z\.]+)'
    match = re.match(pattern, text, re.IGNORECASE)
    
    if not match:
        raise ValueError("Invalid format")
    
    ingredient_ru = match.group(1).strip()
    quantity = float(match.group(2))
    unit_ru = match.group(3).strip().lower()
    
    # Переводим на английский
    ingredient_en = translate_to_english(ingredient_ru)
    unit_en = translate_to_english(unit_ru)
    
    return ingredient_en, quantity, unit_en

def parse_food_input_ru(text: str):
    """Парсит ввод пользователя без перевода (для отображения)"""
    text = text.strip()
    pattern = r'(.+?)\s+(\d+\.?\d*)\s*([а-яa-z\.]+)'
    match = re.match(pattern, text, re.IGNORECASE)
    
    if not match:
        raise ValueError("Invalid format")
    
    ingredient = match.group(1).strip()
    quantity = float(match.group(2))
    unit = match.group(3).strip().lower()
    
    # Нормализуем единицы измерения для отображения
    unit_display = {
        'g': 'г', 'gram': 'г', 'grams': 'г',
        'ml': 'мл', 'milliliter': 'мл', 'milliliters': 'мл',
        'piece': 'шт', 'pcs': 'шт',
        'tbsp': 'ст.л.', 'tablespoon': 'ст.л.', 'tablespoons': 'ст.л.',
        'tsp': 'ч.л.', 'teaspoon': 'ч.л.', 'teaspoons': 'ч.л.',
        'kg': 'кг', 'l': 'л', 'liter': 'л'
    }.get(unit, unit)
    
    return ingredient, quantity, unit_display