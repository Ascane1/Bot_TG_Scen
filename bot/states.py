from aiogram.filters.state import State, StatesGroup


class ContentBotState(StatesGroup):
    """Состояния для FSM бота генерации контента."""

    waiting_for_topic = State()
    selecting_subtopic = State()
