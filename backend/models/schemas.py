from typing import Optional

from pydantic import BaseModel


class RippleRequest(BaseModel):
    pivot: str


class RippleNode(BaseModel):
    year: str
    headline: str
    cause: str
    consequence: str
    magnitude: str                  # "low" | "medium" | "high"
    second_order: Optional[str] = None


class RippleResponse(BaseModel):
    pivot: str
    domain: str
    era: str
    ripples: list[RippleNode]
    verdict: str
    verdict_score: str              # "positive" | "negative" | "chaotic"
