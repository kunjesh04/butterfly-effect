from typing import Optional

from pydantic import BaseModel


class RippleRequest(BaseModel):
    pivot: str
    tone: str = "conversational"     # "academic" | "conversational" | "dramatic" | "meme"


class RippleNode(BaseModel):
    year: str
    headline: str
    cause: str
    consequence: str
    magnitude: str                   # "low" | "medium" | "high"
    second_order: Optional[str] = None
    confidence: Optional[str] = None          # "high" | "medium" | "low" — model's historical confidence
    verification_note: Optional[str] = None   # short explanation of confidence level


class RippleResponse(BaseModel):
    pivot: str
    domain: str
    era: str
    ripples: list[RippleNode]
    verdict: str
    verdict_score: str               # "positive" | "negative" | "chaotic"
    tone: str = "conversational"
