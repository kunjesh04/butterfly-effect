from abc import ABC, abstractmethod
from typing import Iterator


class BaseLLM(ABC):
    @abstractmethod
    def invoke(self, prompt: str, system: str = "") -> str:
        """Single call — returns string response."""
        ...

    @abstractmethod
    def stream(self, prompt: str, system: str = "") -> Iterator[str]:
        """Streaming call — yields string chunks."""
        ...
