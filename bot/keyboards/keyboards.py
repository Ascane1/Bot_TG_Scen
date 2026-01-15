import logging
from typing import List

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

logger = logging.getLogger(__name__)


def get_subtopics_keyboard(subtopics: List[str]) -> InlineKeyboardMarkup:
    """
    Создает inline-клавиатуру с подтемами.
    Использует индексы в callback_data, чтобы избежать превышения лимита в 64 байта.
    """
    keyboard = []
    for index, subtopic in enumerate(subtopics):
        button = InlineKeyboardButton(
            text=subtopic,
            callback_data=str(index)  # Передаем индекс вместо текста
        )
        keyboard.append([button])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
