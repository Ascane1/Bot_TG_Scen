"""OpenRouter AI provider implementation.

This module provides the OpenRouterProvider class that implements
the AIProvider interface using OpenRouter API.
"""

import logging
import os
from typing import Any, Dict, List

from openai import AsyncOpenAI

from core.ai.providers import AIProvider


logger = logging.getLogger(__name__)


class OpenRouterProvider(AIProvider):
    """
    AI provider implementation using OpenRouter API.

    OpenRouter provides access to various AI models through a unified API.
    It is compatible with the OpenAI client library.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str = "https://openrouter.ai/api/v1",
    ):
        """
        Initialize the OpenRouter provider.

        Args:
            api_key: OpenRouter API key. If not provided, reads from OPENROUTER_API_KEY env var.
            model: Model ID to use. If not provided, reads from OPENROUTER_MODEL env var.
            base_url: Base URL for the OpenRouter API.
        """
        self._api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self._api_key:
            raise ValueError("OPENROUTER_API_KEY not provided and not set in environment")

        self._model = model or os.getenv("OPENROUTER_MODEL", "google/gemini-2.0-flash-001")
        self._base_url = base_url

        # Initialize async OpenAI client compatible with OpenRouter
        self._client = AsyncOpenAI(
            api_key=self._api_key,
            base_url=self._base_url,
            default_headers={
                "HTTP-Referer": "https://telegram-bot.example.com",
                "X-Title": "Telegram Content Bot",
            },
        )

    async def generate(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Dict[str, Any]:
        """
        Generate content using OpenRouter API.

        Args:
            messages: A list of message dictionaries with 'role' and 'content'.
            model: The specific model ID to use. If "default", uses the configured model.
            temperature: Controls randomness (0.0 to 1.0).
            max_tokens: Maximum number of tokens to generate.

        Returns:
            A dictionary containing the generated response with 'text' key.
        """
        actual_model = model if model != "default" else self._model
        logger.debug(f"[OPENROUTER] Calling API with model={actual_model}")
        logger.debug(f"[OPENROUTER] Messages count={len(messages)}")
        logger.debug(f"[OPENROUTER] Messages preview: {messages[:2] if messages else 'empty'}")

        response = await self._client.chat.completions.create(
            model=actual_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        logger.debug(f"[OPENROUTER] Response received, status=success")
        # Extract the generated text from the response
        generated_text = response.choices[0].message.content
        logger.debug(f"[OPENROUTER] Generated text length: {len(generated_text) if generated_text else 0}")

        return {"text": generated_text}