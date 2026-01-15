import logging
import os
from datetime import datetime
from typing import Any

from aiogram import F, Router
from aiogram.filters.state import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.keyboards import get_subtopics_keyboard
from bot.states import ContentBotState
from core.ai.openrouter_provider import OpenRouterProvider
from core.orchestrator.prompter import PromptOrchestrator

logger = logging.getLogger(__name__)

router = Router(name="content")

# Инициализация провайдера и оркестратора
# В реальном проекте лучше использовать dependency injection (DI),
# но для простоты инициализируем здесь глобально или через фабрику.
api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    logger.error("OPENROUTER_API_KEY not set in environment")

ai_provider = OpenRouterProvider(api_key=api_key)
orchestrator = PromptOrchestrator(ai_provider=ai_provider)


@router.message(StateFilter(ContentBotState.waiting_for_topic))
async def process_topic(message: Message, state: FSMContext) -> None:
    """
    Receives the main topic from the user, generates subtopics,
    and shows them as buttons.
    """
    user_topic = message.text
    
    # Логирование входящего запроса темы
    user = message.from_user
    logger.info(
        f"[TG_BOT] Topic received | "
        f"user_id={user.id if user else 'N/A'} | "
        f"username=@{user.username if user else 'N/A'} | "
        f"topic={user_topic[:100] if user_topic else 'N/A'} | "
        f"timestamp={datetime.now().isoformat()}"
    )
    
    if not user_topic or len(user_topic) < 3:
        await message.answer("Пожалуйста, введите более длинную тему (минимум 3 символа).")
        return

    await message.answer("Генерирую подтемы... Это может занять несколько секунд.")

    try:
        logger.debug(f"[DIAGNOSIS] About to call generate_subtopics with topic='{user_topic}'")
        subtopics = await orchestrator.generate_subtopics(user_topic)
        logger.debug(f"[DIAGNOSIC] generate_subtopics returned: {subtopics}")
        
        # Сохраняем данные в контекст FSM
        await state.update_data(topic=user_topic, subtopics=subtopics)
        
        # Переходим в состояние выбора подтемы
        await state.set_state(ContentBotState.selecting_subtopic)
        
        # Отправляем клавиатуру
        keyboard = get_subtopics_keyboard(subtopics)
        await message.answer("Выберите подтему:", reply_markup=keyboard)

    except Exception as e:
        logger.exception("Error generating subtopics")
        await message.answer("Произошла ошибка при генерации подтем. Попробуйте еще раз или позже.")
        await state.clear()
        await state.set_state(ContentBotState.waiting_for_topic)


@router.callback_query(StateFilter(ContentBotState.selecting_subtopic))
async def process_subtopic_choice(callback: CallbackQuery, state: FSMContext) -> Any:
    """
    Handles the selection of a subtopic via inline button.
    Generates the script.
    """
    await callback.answer()  # Убираем "часики" на кнопке
    
    # Получаем данные состояния
    state_data = await state.get_data()
    subtopics = state_data.get('subtopics', [])
    
    try:
        index = int(callback.data)
        if 0 <= index < len(subtopics):
            chosen_subtopic = subtopics[index]
        else:
            raise ValueError("Invalid index")
    except (ValueError, TypeError) as e:
        logger.error(f"[TG_BOT] Invalid subtopic index: {callback.data}, error: {e}")
        await callback.message.answer("Ошибка выбора подтемы.")
        return
    
    # Логирование входящего callback-запроса
    user = callback.from_user
    logger.info(
        f"[TG_BOT] Subtopic callback received | "
        f"user_id={user.id if user else 'N/A'} | "
        f"username=@{user.username if user else 'N/A'} | "
        f"subtopic_index={index} | "
        f"subtopic_preview={chosen_subtopic[:50]} | "
        f"timestamp={datetime.now().isoformat()}"
    )

    await callback.message.edit_text(f"Вы выбрали: {chosen_subtopic}\nГенерирую сценарий...")

    try:
        script = await orchestrator.generate_script(chosen_subtopic)
        
        # Отправляем сценарий пользователю
        # Если текст длинный, aiogram автоматически разобьет на части (依赖于 настройки)
        await callback.message.answer(script)
        
        # Сбрасываем состояние для начала новой сессии
        current_state_before = await state.get_state()
        await state.clear()

        # Предлагаем начать заново (опционально)
        await callback.message.answer("Хотите сгенерировать что-то еще? Введите новую тему или /start.")

    except Exception as e:
        logger.exception("Error generating script")
        await callback.message.answer("Произошла ошибка при генерации сценария. Попробуйте позже.")
        await state.clear()


@router.message()
async def catch_all_handler(message: Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    logger.debug(f"[DIAGNOSIS] Catch-all handler triggered. Message: {message.text}, State: {current_state}")
