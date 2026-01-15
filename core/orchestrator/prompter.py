import logging
from typing import Any, Dict, List

from core.ai.providers import AIProvider

logger = logging.getLogger(__name__)


class PromptOrchestrator:
    """
    Manages the generation logic and prompt construction.
    """

    def __init__(self, ai_provider: AIProvider):
        self.ai_provider = ai_provider

    def generate_subtopics_prompt(self, topic: str) -> List[Dict[str, str]]:
        """
        Create the prompt for generating 5 subtopics.
        """
        return [
            {
                "role": "system",
                "content": "You are a helpful assistant that generates content ideas. "
                           "Given a topic, you must generate exactly 5 distinct subtopics. "
                           "Return ONLY the subtopics, one per line, with no numbering or bullets."
            },
            {
                "role": "user",
                "content": f"Generate 5 subtopics for this video/文章 topic: {topic}"
            }
        ]

    def generate_script_prompt(self, subtopic: str) -> List[Dict[str, str]]:
        """
        Create the prompt for generating a video script.
        """
        return [
            {
                "role": "system",
                "content": "You are a professional scriptwriter. "
                           "Write a detailed text script for a 1-3 minute video based on the provided subtopic. "
                           "Structure it with an Intro, Main Body, and Conclusion. "
                           "Write in a conversational, engaging style suitable for a YouTube/TikTok video."
            },
            {
                "role": "user",
                "content": f"Write a video script for: {subtopic}"
            }
        ]

    async def generate_subtopics(self, topic: str) -> List[str]:
        """
        Generate subtopics and validate the result.
        """
        logger.debug(f"[ORCHESTRATOR] generate_subtopics called with topic='{topic}'")
        messages = self.generate_subtopics_prompt(topic)
        logger.debug(f"[ORCHESTRATOR] Generated messages: {messages}")
        response = await self.ai_provider.generate(messages=messages, temperature=0.8)
        logger.debug(f"[ORCHESTRATOR] AI response: {response}")

        if "error" in response:
            logger.error(f"Failed to generate subtopics: {response['error']}")
            raise Exception("Failed to generate subtopics")

        text = response.get("text", "").strip()
        logger.debug(f"[ORCHESTRATOR] Extracted text: '{text}'")
        # Basic validation: split by newlines and clean up
        subtopics = [line.strip() for line in text.split('\n') if line.strip()]
        logger.debug(f"[ORCHESTRATOR] Parsed subtopics: {subtopics}")
        
        # Ensure we have at least some results, slice to 5 max
        if not subtopics:
            subtopics = ["Error: No subtopics generated"]
        
        return subtopics[:5]

    async def generate_script(self, subtopic: str) -> str:
        """
        Generate a video script.
        """
        logger.debug(f"[ORCHESTRATOR] generate_script called with subtopic='{subtopic}'")
        messages = self.generate_script_prompt(subtopic)
        logger.debug(f"[ORCHESTRATOR] Generated messages: {messages}")
        response = await self.ai_provider.generate(messages=messages, temperature=0.7, max_tokens=1024)
        logger.debug(f"[ORCHESTRATOR] AI response: {response}")

        if "error" in response:
            logger.error(f"Failed to generate script: {response['error']}")
            raise Exception("Failed to generate script")

        return response.get("text", "").strip()
