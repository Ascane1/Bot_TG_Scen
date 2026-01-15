from abc import ABC, abstractmethod
from typing import Any, Dict, List


class AIProvider(ABC):
    """
    Abstract base class for AI providers.

    Ensures a consistent interface for generating content
    regardless of the underlying model (Qwen, GPT, etc.).
    """

    @abstractmethod
    async def generate(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Dict[str, Any]:
        """
        Generate content based on the provided messages.

        Args:
            messages: A list of message dictionaries with 'role' and 'content'.
            model: The specific model ID to use.
            temperature: Controls randomness (0.0 to 1.0).
            max_tokens: Maximum number of tokens to generate.

        Returns:
            A dictionary containing the generated response.
        """
        pass
