import json

from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)

SYSTEM = (
    "You are assessing your own historical confidence in a causal chain. "
    "For each ripple event, evaluate whether the year, headline, and key claims "
    "are drawn from solid facts in your training data, or are uncertain/speculative. "
    "You are NOT judging whether the alternate-history event is plausible — "
    "you are judging how confident you are in the real-world historical facts you referenced. "
    "High confidence: well-documented facts you are certain about. "
    "Medium confidence: broadly accurate but with some uncertainty around specifics. "
    "Low confidence: recent events near your knowledge cutoff, or details you are unsure of. "
    "Respond ONLY with a valid JSON array parallel to the input chain. No preamble, no markdown fences. "
    'Each element: {"ripple_index": 0, "confidence": "high|medium|low", '
    '"note": "one short sentence explaining your confidence level"}'
)


def validate_ripples(state: RippleState) -> dict:
    chain_len = len(state["ripple_chain"])
    log.info("Node [validator] START | validating %d ripples", chain_len)

    llm = get_llm()
    chain_json = json.dumps(state["ripple_chain"], indent=2)
    prompt = (
        f'Original pivot: "{state["user_input"]}"\n\n'
        f"Ripple chain to assess:\n{chain_json}\n\n"
        "Return a JSON array with your historical confidence for each ripple."
    )

    raw = llm.invoke(prompt, system=SYSTEM)
    try:
        notes = parse_json_response(raw, context="validator")
    except Exception:
        log.warning("Node [validator] JSON parse failed, retrying")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON array, nothing else.",
            system=SYSTEM,
        )
        notes = parse_json_response(raw2, context="validator-retry")

    # Ensure we have a note for every ripple; fill missing with medium/unknown
    ripple_count = len(state["ripple_chain"])
    indexed = {n.get("ripple_index", i): n for i, n in enumerate(notes)}
    merged = []
    for i in range(ripple_count):
        entry = indexed.get(i, {"ripple_index": i, "confidence": "medium", "note": "Confidence not assessed."})
        merged.append(entry)

    log.info("Node [validator] DONE | notes_count=%d", len(merged))
    return {"validation_notes": merged}
