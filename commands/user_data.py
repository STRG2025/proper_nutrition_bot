import logging 
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from keyboards.user_data_keyboards import set_change_gender_keyboard, set_change_goal_keyboard, cancel_registration_keyboard
from database.crud import UserCRUD
from database.models import Users
from states.states import UserDataState

logger = logging.getLogger(__name__)

user_data_router = Router()


@user_data_router.message(Command('create_profile'))
async def cmd_create_profile(message: Message, state: FSMContext):
    await message.answer(
        "📝 Начнём регистрацию!\n"
        "Укажите ваш пол (мужской/женский):",
        reply_markup= set_change_gender_keyboard(),
    )
    await state.set_state(UserDataState.GET_GENDER)

@user_data_router.message(
    StateFilter(
        UserDataState.GET_GENDER,
        UserDataState.GET_AGE, 
        UserDataState.GET_WEIGHT,
        UserDataState.GET_HEIGHT,
        UserDataState.GET_GOAL
    ),
    F.text.lower() == "❌ отменить регистрацию"
)
async def cmd_cancel_registration(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Регистрация отменена. Профиль не создан.",
        reply_markup=ReplyKeyboardRemove()
    )
    
@user_data_router.message(UserDataState.GET_GENDER, F.text.lower().in_(["мужской", "женский"]))
async def cmd_process_gender(message: Message, state: FSMContext):
    await state.update_data(gender=message.text.lower())
    await message.answer("Сколько вам полных лет? (Целое число от 10 до 120):",
                        reply_markup=cancel_registration_keyboard())
    await state.set_state(UserDataState.GET_AGE)

@user_data_router.message(UserDataState.GET_AGE)
async def cmd_process_age(message: Message, state: FSMContext):
    if not message.text.isdigit() or not (10 <= int(message.text) <= 120):
        await message.answer("Пожалуйста, введите корректный возраст (12-120):")
        return
      
    await state.update_data(age = int(message.text))
    await message.answer('Введите ваш текущий вес в кг (например, 70):',
                         reply_markup=cancel_registration_keyboard())
    await state.set_state(UserDataState.GET_WEIGHT)

@user_data_router.message(UserDataState.GET_WEIGHT)
async def process_weight(message: Message, state: FSMContext):
    if not message.text.isdigit() or not (30 <= int(message.text) <= 300):
        await message.answer("Пожалуйста, введите корректный вес (30-300 кг):")
        return
    
    await state.update_data(weight=int(message.text))
    await message.answer("Введите ваш рост в см (например, 175):",
                         reply_markup=cancel_registration_keyboard())
    await state.set_state(UserDataState.GET_HEIGHT)

@user_data_router.message(UserDataState.GET_HEIGHT)
async def process_height(message: Message, state: FSMContext):
    if not message.text.isdigit() or not (100 <= int(message.text) <= 250):
        await message.answer("Пожалуйста, введите корректный рост (100-250 см):")
        return
    
    await state.update_data(height=int(message.text))
    await message.answer(
        "Выберите вашу основную цель:",
        reply_markup= set_change_goal_keyboard()
    )
    await state.set_state(UserDataState.GET_GOAL)

@user_data_router.message(UserDataState.GET_GOAL)
async def process_goal(message: Message, state: FSMContext):
    goal_mapping = {
        "Похудение": "weight_loss",
        "Поддержание веса": "maintenance",
        "Набор мышечной массы": "muscle_gain"
    }

    if message.text not in goal_mapping:
        await message.answer("Пожалуйста, выберите цель из предложенных вариантов")
        return
    
    user_data = await state.get_data()
    user_data['goal'] = goal_mapping[message.text]
    user = Users(
        user_id=message.from_user.id,
        gender=user_data['gender'],
        age=user_data['age'],
        weight=user_data['weight'],
        height=user_data['height'],
        goal=goal_mapping[message.text],
        registration_date=datetime.now()
    )
    
    await UserCRUD.create_user(user)
    await state.clear()
    await message.answer("✅ Данные сохранены!\n")
    
