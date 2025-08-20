import asyncio
import logging
from aiogram import Dispatcher, Bot
from commands.handlers import handlers_router
from commands.user_data import user_data_router
from commands.user_profile import user_profile_router
from commands.api import edamam_router
from database.connection import Database
from config.config import token

logger = logging.getLogger(__name__)

async def main():
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(filename)s:%(lineno)d #%(levelname)-8s '
               '[%(asctime)s] - %(name)s - %(message)s'
    )

    logger.info('Starting bot...')
    
    await Database.get_pool()
    
    bot = Bot(token=token)
    dp = Dispatcher()
    
    dp.include_router(handlers_router)
    dp.include_router(user_data_router)
    dp.include_router(user_profile_router)
    dp.include_router(edamam_router)
    
    try:
        logger.info('Bot is running...')
        await dp.start_polling(bot)
    finally:
        await Database.close_pool()
        logger.info('Pool closed')

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info('Bot stopped by user')