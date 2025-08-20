import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove, KeyboardButton, ReplyKeyboardMarkup
from database.crud import UserCRUD
from aiogram.fsm.context import FSMContext
from keyboards.user_data_keyboards import get_profile_editing_keyboard, set_gender_keyboard, set_goal_keyboard, get_editing_confirmation_keyboard, get_variable_cancel_keyboard
from states.states import ProfileEditing

logger = logging.getLogger(__name__)

user_profile_router = Router()

FIELD_MAPPING = {
    'пол': 'gender',
    'возраст': 'age',
    'вес': 'weight',
    'рост': 'height',
    'цель': 'goal'
}

@user_profile_router.message(Command('show_profile'))
async def cmd_show_profile(message: Message):
    user_id = message.from_user.id
    profile = await UserCRUD.get_user(user_id)

    if not profile:
        await message.answer("Профиль не найден. Создайте профиль командой /create_profile")
        return
    
    response = (
        "👤 Ваш профиль:\n\n"
        f"♂️ Пол: {profile.gender}\n"
        f"🎂 Возраст: {profile.age}\n"
        f"⚖️ Вес: {profile.weight} кг\n"
        f"📏 Рост: {profile.height} см\n"
        f"🎯 Цель: {profile.goal}\n" 
     )
    
    await message.answer(response)

@user_profile_router.message(Command("change_profile"))
async def start_editing(message: Message, state: FSMContext):
    # Загружаем текущий профиль
    profile = await UserCRUD.get_user(message.from_user.id)
    if not profile:
        await message.answer("Сначала создайте профиль командой /create_profile")
        return
    
    # Сохраняем исходные данные в состоянии
    await state.update_data(original_data=profile.model_dump(), changes ={})
    
    await message.answer(
        "Редактирование профиля. Выберите параметр для изменения:",
        reply_markup=get_profile_editing_keyboard()
    )
    await state.set_state(ProfileEditing.EDITING)

@user_profile_router.message(ProfileEditing.EDITING, F.text.in_(["Пол", "Возраст", "Вес", "Рост", "Цель", "❌ Отменить"]))
async def select_field(message: Message, state: FSMContext):
    field = message.text.lower()
    if field == '❌ отменить':  # Исправлено на нижний регистр
        # Нужно обработать отмену, а не продолжать выполнение
        data = await state.get_data()
        changes = data.get('changes', {})
        
        if not changes:
            await state.clear()
            await message.answer(
                "Редактирование профиля завершено. Изменений не внесено.",
                reply_markup=ReplyKeyboardRemove()
            )
            return  # Важно: прерываем выполнение функции!
        else:
            await message.answer(
                "У вас есть несохраненные изменения. Выберите действие:",
                reply_markup=ReplyKeyboardMarkup(
                    keyboard=[
                        [KeyboardButton(text="💾 Сохранить изменения")],
                        [KeyboardButton(text="🗑️ Отменить все изменения")]
                    ],
                    resize_keyboard=True
                )
            )
            return  # Прерываем выполнение
    
    # Если это не отмена, продолжаем как обычно
    await state.update_data(current_field=field)
    
    if field == "пол":
        keyboard = set_gender_keyboard()
        keyboard.keyboard.append([KeyboardButton(text="↩️ Отменить изменения")])
        await message.answer("Выберите пол:", reply_markup=keyboard)
    elif field == "цель":
        keyboard = set_goal_keyboard()
        keyboard.keyboard.append([KeyboardButton(text="↩️ Отменить изменения")])
        await message.answer("Выберите цель:", reply_markup=keyboard)
    elif field in ["возраст", "вес", "рост"]:
        await message.answer(
            f"Введите новое значение для {field}:",
            reply_markup=get_variable_cancel_keyboard(has_changes=False)
        )

# Обработка вариативной отмены
@user_profile_router.message(
    ProfileEditing.EDITING, 
    F.text.in_(["↩️ Отменить изменения", "❌ Завершить без изменений"])
)
async def handle_variable_cancel(message: Message, state: FSMContext):
    data = await state.get_data()
    changes = data.get('changes', {})
    current_field = data.get('current_field')
    
    if current_field and message.text == "↩️ Отменить изменения":
        # Отмена текущего редактирования поля
        await message.answer(
            f"Редактирование {current_field} отменено.",
            reply_markup=get_variable_cancel_keyboard(has_changes=bool(changes))
        )
        await state.update_data(current_field=None)  # Сбрасываем текущее поле
    elif not changes:  # Нет изменений - полный выход
        await state.clear()
        await message.answer(
            "Редактирование профиля завершено. Изменений не внесено.",
            reply_markup=ReplyKeyboardRemove()
        )
    else:  # Есть изменения, предлагаем выбор
        await message.answer(
            "У вас есть несохраненные изменения. Выберите действие:",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text="💾 Сохранить изменения")],
                    [KeyboardButton(text="🗑️ Отменить все изменения")]
                ],
                resize_keyboard=True
            )
        )

# Отмена всех изменений с подтверждением
@user_profile_router.message(ProfileEditing.EDITING, F.text == "🗑️ Отменить все изменения")
async def cancel_all_changes(message: Message, state: FSMContext):
    await message.answer(
        "Вы уверены, что хотите отменить ВСЕ изменения?",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="✅ Да, отменить всё")],
                [KeyboardButton(text="↩️ Нет, продолжить")]
            ],
            resize_keyboard=True
        )
    )

# Подтверждение отмены всех изменений
@user_profile_router.message(ProfileEditing.EDITING, F.text == "✅ Да, отменить всё")
async def confirm_cancel_all(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Все изменения отменены. Профиль не изменен.",
        reply_markup=ReplyKeyboardRemove()
    )

# Сохранение изменений
@user_profile_router.message(ProfileEditing.EDITING, F.text == "💾 Сохранить изменения")
async def request_save(message: Message, state: FSMContext):
    data = await state.get_data()
    changes = data.get('changes', {})
    
    if not changes:
        await message.answer("Нет изменений для сохранения")
        return
    
    # Формируем сообщение с изменениями
    changes_text = "\n".join([f"{k}: {v}" for k, v in changes.items()])
    await message.answer(
        f"Сохранить следующие изменения?\n\n{changes_text}",
        reply_markup=get_editing_confirmation_keyboard()
    )
    await state.set_state(ProfileEditing.CONFIRMATION)

# Подтверждение сохранения
@user_profile_router.message(ProfileEditing.CONFIRMATION, F.text == "✅ Да, сохранить")
async def confirm_save(message: Message, state: FSMContext):
    data = await state.get_data()
    changes = data.get('changes', {})
    
    # Преобразуем русские ключи в английские
    english_changes = {}
    for russian_key, value in changes.items():
        if russian_key in FIELD_MAPPING:
            english_key = FIELD_MAPPING[russian_key]
            english_changes[english_key] = value
    
    if not english_changes:
        await message.answer("Нет изменений для сохранения")
        return
    
    if await UserCRUD.update_user(message.from_user.id, **english_changes):
        await message.answer("✅ Изменения сохранены!", reply_markup=ReplyKeyboardRemove())
    else:
        await message.answer("❌ Не удалось сохранить изменения")
    
    await state.clear()

# Продолжить редактирование
@user_profile_router.message(ProfileEditing.CONFIRMATION, F.text == "🔄 Продолжить редактирование")
async def continue_editing(message: Message, state: FSMContext):
    await message.answer(
        "Продолжаем редактирование. Выберите параметр:",
        reply_markup=get_profile_editing_keyboard()
    )
    await state.set_state(ProfileEditing.EDITING)

@user_profile_router.message(ProfileEditing.EDITING)
async def process_field_value(message: Message, state: FSMContext):
    data = await state.get_data()
    current_field = data.get('current_field')
        
    if not current_field:
        await message.answer("Сначала выберите параметр для изменения")
        return
        
    # Валидация ввода
    if current_field == "возраст" and not message.text.isdigit():
        await message.answer("Пожалуйста, введите число для возраста")
        return
        
    # Сохраняем изменение
    changes = data.get('changes', {})
    changes[current_field] = message.text
    await state.update_data(changes=changes)
    
    await message.answer(
        f"✅ {current_field.capitalize()} изменен на: {message.text}",
        reply_markup=get_variable_cancel_keyboard(has_changes=True)  # Теперь есть изменения
    )
    await state.update_data(current_field=None)  # Сбрасываем текущее поле

async def cancel_editing(message: Message, state: FSMContext):
    await message.answer(
        "Изменения отменены. Профиль не был изменён.",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.clear()