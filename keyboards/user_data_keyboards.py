from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def set_gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text= 'Мужской')],
            [KeyboardButton(text= 'Женский')],
        ],
        resize_keyboard= True,
        one_time_keyboard= True
    )

def set_change_gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text= 'Мужской')],
            [KeyboardButton(text= 'Женский')],
            [KeyboardButton(text="❌ Отменить регистрацию")]
        ],
        resize_keyboard= True,
        one_time_keyboard= True
    )

def set_change_goal_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Похудение")],
            [KeyboardButton(text="Поддержание веса")],
            [KeyboardButton(text="Набор мышечной массы")],
            [KeyboardButton(text="❌ Отменить регистрацию")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def set_goal_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Похудение")],
            [KeyboardButton(text="Поддержание веса")],
            [KeyboardButton(text="Набор мышечной массы")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def get_profile_editing_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Пол"), KeyboardButton(text="Возраст")],
            [KeyboardButton(text="Вес"), KeyboardButton(text="Рост")],
            [KeyboardButton(text="Цель")],
            [KeyboardButton(text="💾 Сохранить изменения"), KeyboardButton(text="❌ Отменить")],
        ],
        resize_keyboard=True
    )

def get_editing_confirmation_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Да, сохранить")],
            [KeyboardButton(text="🔄 Продолжить редактирование")],
            [KeyboardButton(text="❌ Нет, отменить")],
        ],
        resize_keyboard=True
    )

def cancel_registration_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отменить регистрацию")]
        ],
        resize_keyboard=True
    )

def get_variable_cancel_keyboard(has_changes: bool = False):
    if has_changes:
        return ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="💾 Сохранить изменения")],
                [KeyboardButton(text="↩️ Отменить изменения")]
            ],
            resize_keyboard=True
        )
    else:
        return ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="❌ Завершить без изменений")]
            ],
            resize_keyboard=True
        )
