# Альтернативный вариант main.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import TOKEN
from chatbot import router
from keep_alive import keep_alive


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

keep_alive()

async def main():
    logger.info("Запуск бота СтройКалькулятор 2026")
    
    storage = MemoryStorage()
    
    # Просто убираем parse_mode отсюда
    bot = Bot(token=TOKEN)  # Без parse_mode
    dp = Dispatcher(storage=storage)
    
    dp.include_router(router)
    
    await bot.delete_webhook(drop_pending_updates=True)
    
    try:
        logger.info("Бот успешно запущен!")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main()) 