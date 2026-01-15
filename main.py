import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

# Настройка логирования
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    """Точка входа в приложение."""
    # Загрузка переменных окружения
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        logger.error(".env file not found!")
        return

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    openrouter_key = os.getenv("OPENROUTER_API_KEY")

    if not bot_token or not openrouter_key:
        logger.error("Missing TELEGRAM_BOT_TOKEN or OPENROUTER_API_KEY")
        return

    # Инициализация бота и диспетчера
    bot = Bot(token=bot_token)
    dp = Dispatcher()

    # Импорт роутеров (для регистрации хендлеров)
    # Используем late import, чтобы избежать циклических импортов
    from bot.handlers import common
    from bot.handlers import content

    # Регистрация роутеров
    dp.include_router(common.router)
    dp.include_router(content.router)

    logger.info("Starting Content Bot...")

    # Пропуск накопившихся обновлений (опционально)
    await bot.delete_webhook(drop_pending_updates=True)

    # Запуск polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped")
