import logging
from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

logger = logging.getLogger(__name__)

handlers_router = Router()

@handlers_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        'Привет! Я бот, который будет считать баланс калорий, \n'
        'жиров, белков и углеводов в вашей еде \n'
        'Для получения подсказки по командам нажмите /help'
    )

@handlers_router.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer(
        'Чтобы создать профиль, нажмите /create_profile \n'
        'Чтобы посмотреть свой профиль, нажмите /show_profile \n'
        'Чтобы изменить данные в своём профиле, нажмите /change_profile \n'
        'Чтобы сделать запись о приёме пищи, нажмите /nutrition \n'
        'Чтобы посмотреть статистику, нажмите /stats'
    )
    
    