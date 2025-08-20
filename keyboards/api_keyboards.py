from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_nutrition_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Добавить приём пищи")],
            [KeyboardButton(text="Отменить")]
        ],
        resize_keyboard=True
    )
    return keyboard

def get_nutrition_inline_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Добавить приём пищи", callback_data="add_meal")],
        [InlineKeyboardButton(text="Назад", callback_data="back")]
    ])
    return keyboard