from typing import Iterator

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.llms.base import BaseLLM
from backend.logger import get_logger

log = get_logger(__name__)


class GoogleLLM(BaseLLM):
    """
    Google AI Studio provider — free tier at https://aistudio.google.com
    Recommended free models:
      - gemini-2.0-flash         (fast, generous free quota)
      - gemini-2.0-flash-lite    (lightest, most quota)
      - gemma-3-27b-it           (Gemma 3 instruct, free via AI Studio)
    """

    def __init__(self, model_id: str, api_key: str):
        self.model_id = model_id
        self.client = ChatGoogleGenerativeAI(model=model_id, google_api_key=api_key)
        log.info("GoogleLLM initialised | model=%s", model_id)

    @property
    def _supports_system_message(self) -> bool:
        # Gemma models don't support system instructions; Gemini models do.
        return not self.model_id.lower().startswith("gemma")

    def _build_messages(self, prompt: str, system: str):
        messages = []
        if system:
            if self._supports_system_message:
                messages.append(SystemMessage(content=system))
            else:
                # Merge system into the human turn for models that don't support it
                log.debug("Model %s doesn't support system messages — merging into user turn", self.model_id)
                prompt = f"{system}\n\n{prompt}"
        messages.append(HumanMessage(content=prompt))
        return messages

    @staticmethod
    def _extract_text(content) -> str:
        """
        AIMessage.content can be a str OR a list of content-part dicts
        (e.g. [{"type": "text", "text": "..."}]) depending on the model.
        Always return a plain string.
        """
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts = []
            for part in content:
                if isinstance(part, str):
                    parts.append(part)
                elif isinstance(part, dict):
                    parts.append(part.get("text", ""))
            return "".join(parts)
        return str(content)

    def invoke(self, prompt: str, system: str = "") -> str:
        log.debug("Google invoke | model=%s | prompt_preview=%.80r", self.model_id, prompt)
        response = self.client.invoke(self._build_messages(prompt, system))
        text = self._extract_text(response.content)
        log.debug("Google response | chars=%d", len(text))
        return text

    def stream(self, prompt: str, system: str = "") -> Iterator[str]:
        log.debug("Google stream | model=%s | prompt_preview=%.80r", self.model_id, prompt)
        for chunk in self.client.stream(self._build_messages(prompt, system)):
            yield self._extract_text(chunk.content)
