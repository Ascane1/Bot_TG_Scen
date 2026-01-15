import logging
from datetime import datetime

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.states import ContentBotState


router = Router(name="common")
logger = logging.getLogger(__name__)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """
    Handles the /start command.
    Greets the user and asks for a topic.
    """
    # Устанавливаем начальное состояние FSM
    await state.set_state(ContentBotState.waiting_for_topic)
    
    # Логирование входящего запроса
    user = message.from_user
    logger.info(
        f"[TG_BOT] Command /start received | "
        f"user_id={user.id if user else 'N/A'} | "
        f"username=@{user.username if user else 'N/A'} | "
        f"full_name={user.full_name if user else 'N/A'} | "
        f"timestamp={datetime.now().isoformat()}"
    )
    
    await message.answer(
        text="Привет! Я бот, который помогает генерировать идеи для видео.\n\n"
             "Введите тему вашего будущего видео, и я предложу 5 подтем."
    )
