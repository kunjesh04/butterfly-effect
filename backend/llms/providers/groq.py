from typing import Iterator

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from backend.llms.base import BaseLLM
from backend.logger import get_logger

log = get_logger(__name__)


class GroqLLM(BaseLLM):
    """
    Groq provider — free tier at https://console.groq.com
    Recommended free models:
      - llama-3.3-70b-versatile  (best quality)
      - llama3-8b-8192           (fastest)
      - gemma2-9b-it             (Google's Gemma 2 via Groq)
      - mixtral-8x7b-32768       (long context)
    """

    def __init__(self, model_id: str, api_key: str):
        self.model_id = model_id
        self.client = ChatGroq(model=model_id, api_key=api_key)
        log.info("GroqLLM initialised | model=%s", model_id)

    def _build_messages(self, prompt: str, system: str):
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return messages

    def invoke(self, prompt: str, system: str = "") -> str:
        log.debug("Groq invoke | model=%s | prompt_preview=%.80r", self.model_id, prompt)
        response = self.client.invoke(self._build_messages(prompt, system))
        log.debug("Groq response | chars=%d", len(response.content))
        return response.content

    def stream(self, prompt: str, system: str = "") -> Iterator[str]:
        log.debug("Groq stream | model=%s | prompt_preview=%.80r", self.model_id, prompt)
        for chunk in self.client.stream(self._build_messages(prompt, system)):
            yield chunk.content
