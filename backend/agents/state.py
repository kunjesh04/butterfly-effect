from typing import Optional, TypedDict


class RippleState(TypedDict):
    user_input: str                    # Raw user input
    tone: str                          # "academic" | "conversational" | "dramatic" | "meme"
    domain: str                        # e.g. "political", "scientific", "cultural"
    era: str                           # e.g. "19th century Europe"
    key_dependencies: list[str]        # What breaks when the pivot happens
    ripple_chain: list[dict]           # List of {year, headline, cause, consequence, magnitude}
    validation_notes: list[dict]       # [{ripple_index, confidence, note}] from validator node
    second_order_effects: list[dict]   # Unexpected downstream effects per ripple
    verdict: str                       # Net-humanity judgment paragraph
    verdict_score: str                 # "positive" | "negative" | "chaotic"
    error: Optional[str]
