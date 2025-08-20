import logging
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove
from states.states import NutritionStates
from api.edamam_service import EdamamService
from database.crud import UserCRUD
from api.parser import parse_food_input, parse_food_input_ru
from keyboards.api_keyboards import get_nutrition_keyboard, get_nutrition_inline_keyboard  # Добавляем импорт inline клавиатуры

logger = logging.getLogger(__name__)
edamam_router = Router()

@edamam_router.message(Command('nutrition'))
async def add_food_product(message: Message, state: FSMContext):
    await message.answer(
        "Для создания записи о приёме пищи \n"
        "нажмите кпопку 'Добавить приём пищи' \n"
        "❌ Для отмены нажмите кнопку 'Отменить' \n",
        parse_mode="HTML",
        reply_markup=get_nutrition_keyboard()  # Оставляем обычную клавиатуру
    )
    await state.set_state(NutritionStates.WAITING_FOOD_INPUT)

# Обработчик для кнопки "Отменить"
@edamam_router.message(NutritionStates.WAITING_FOOD_INPUT, F.text.lower().in_(['отменить', 'cancel']))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Добавление продукта отменено",
        reply_markup=ReplyKeyboardRemove()
    )

# Обработчик для кнопки "Добавить приём пищи"
@edamam_router.message(NutritionStates.WAITING_FOOD_INPUT, F.text == "Добавить приём пищи")
async def handle_add_meal(message: Message, state: FSMContext):
    await message.answer(
        "📝 Введите продукт в формате:\n"
        "<b>название количествоединица</b>\n\n"
        "📋 Примеры:\n"
        "• <i>яйца 2шт</i>\n"
        "• <i>молоко 300мл</i>\n"
        "• <i>курица 150г</i>\n"
        "• <i>рис 100г</i>\n\n"
        "❌ Для отмены нажмите кнопку 'Отменить'",
        parse_mode="HTML",
        reply_markup=get_nutrition_keyboard()  # Оставляем обычную клавиатуру
    )

# Основной обработчик ввода продуктов
@edamam_router.message(NutritionStates.WAITING_FOOD_INPUT)
async def process_food_input(message: Message, state: FSMContext):
    # Пропускаем сообщения, которые являются командами клавиатуры
    if message.text in ["Добавить приём пищи", "Отменить"]:
        return
        
    processing_msg = await message.answer("⏳ Обрабатываю запрос...")
    
    try:
        # Парсим и переводим на английский для API
        ingredient_en, quantity, unit_en = parse_food_input(message.text)
        # Парсим для отображения пользователю
        ingredient_ru, quantity_display, unit_display = parse_food_input_ru(message.text)
        
        # Получаем данные от API с английским названием
        raw_data = await EdamamService.get_nutrition_data(ingredient_en, quantity, unit_en)
        
        if not raw_data:
            await processing_msg.edit_text(
                "❌ <b>Ошибка API!</b>\n\n"
                "Попробуйте позже или проверьте настройки API.",
                parse_mode="HTML"
            )
            await state.clear()
            return
        
        # Парсим nutritional data
        nutrition = EdamamService.parse_nutrition_data(raw_data)
        
        if not nutrition or nutrition['calories'] <= 0:
            await processing_msg.edit_text(
                "❌ <b>Продукт не найден!</b>\n\n"
                f"Не удалось найти данные для: <b>{ingredient_ru}</b>\n\n"
                "Попробуйте:\n"
                "• Уточнить название\n"
                "• Проверить написание\n"
                "• Использовать другой продукт",
                parse_mode="HTML"
            )
            await state.clear()
            return
        
        # Сохраняем в базу данных
        await UserCRUD.add_food_entry(
            user_id=message.from_user.id,
            food_name=ingredient_ru,
            calories=nutrition['calories'],
            protein=nutrition['protein'],
            fat=nutrition['fat'],
            carbs=nutrition['carbs'],
            quantity=quantity,
            unit=unit_display
        )
        
        # Показываем результат
        await processing_msg.edit_text(
            f"✅ <b>Добавлено успешно!</b>\n\n"
            f"🍎 <b>{ingredient_ru}</b> - {quantity_display}{unit_display}\n"
            f"🔥 <b>Энергия:</b> {nutrition['calories']:.1f} ккал\n"
            f"🥩 <b>Белки:</b> {nutrition['protein']:.1f}г\n"
            f"🥑 <b>Жиры:</b> {nutrition['fat']:.1f}г\n"
            f"🍞 <b>Углеводы:</b> {nutrition['carbs']:.1f}г\n\n",
            parse_mode="HTML"
        )
        
        # После успешного добавления, снова показываем клавиатуру для добавления следующего продукта
        await message.answer(
            "📝 Вы можете добавить ещё один продукт или нажать 'Отменить'",
            reply_markup=get_nutrition_keyboard()  # Оставляем обычную клавиатуру
        )

    except (ValueError, IndexError):
        # Заменяем reply_markup на inline-клавиатуру для edit_text
        await processing_msg.edit_text(
            "❌ <b>Неправильный формат!</b>\n\n"
            "📝 Правильные примеры:\n"
            "• <i>яйца 2шт</i>\n"
            "• <i>молоко 300мл</i>\n"
            "• <i>курица 150г</i>\n"
            "• <i>рис 100г</i>\n\n"
            "📋 Поддерживаемые единицы:\n"
            "г, мл, шт, ст.л., ч.л.",
            parse_mode="HTML",
            reply_markup=get_nutrition_inline_keyboard()  # Используем inline-клавиатуру
        )
    
    except Exception as exp:
        logger.error(f"Unexpected error: {exp}")
        # Заменяем reply_markup на inline-клавиатуру для edit_text
        await processing_msg.edit_text(
            "❌ Произошла непредвиденная ошибка при обработке запроса",
            reply_markup=get_nutrition_inline_keyboard()  # Используем inline-клавиатуру
        )