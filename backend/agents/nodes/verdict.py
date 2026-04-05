import json

from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)

_JSON_FORMAT = (
    "Respond ONLY with valid JSON. No preamble, no markdown fences. "
    'Format: {"verdict": "2-3 sentence judgment...", "verdict_score": "positive|negative|chaotic"}'
)

_SYSTEMS = {
    "academic": (
        "You are a historian delivering a scholarly assessment. "
        "Given a counterfactual ripple chain and its second-order effects, compose a 2-3 sentence verdict: "
        "was this pivot net positive or negative for humanity, or too complex to categorise definitively? "
        "Cite specific consequences from the chain. Employ measured, evidence-based reasoning. "
        + _JSON_FORMAT
    ),
    "conversational": (
        "You are a historian delivering a final judgment. "
        "Given a counterfactual ripple chain and its second-order effects, write a 2-3 sentence verdict: "
        "was this pivot net positive or negative for humanity, or purely chaotic? "
        "Be opinionated and specific. Reference actual consequences from the chain. "
        + _JSON_FORMAT
    ),
    "dramatic": (
        "You are history's final judge, delivering a verdict that echoes through time. "
        "Given a counterfactual ripple chain and its second-order effects, pronounce a 2-3 sentence verdict: "
        "did this pivot lift humanity or drag it into darkness — or did it unleash forces too wild to name? "
        "Be bold. Be specific. Reference the actual consequences that sealed the world's fate. "
        + _JSON_FORMAT
    ),
}


def generate_verdict(state: RippleState) -> dict:
    log.info(
        "Node [verdict] START | tone=%s | ripples=%d | second_order=%d",
        state.get("tone", "conversational"),
        len(state["ripple_chain"]),
        len(state["second_order_effects"]),
    )

    tone = state.get("tone", "conversational")
    system = _SYSTEMS.get(tone, _SYSTEMS["conversational"])

    llm = get_llm()
    chain_json = json.dumps(state["ripple_chain"], indent=2)
    second_json = json.dumps(state["second_order_effects"], indent=2)
    prompt = (
        f'Pivot: "{state["user_input"]}"\n\n'
        f"Ripple chain:\n{chain_json}\n\n"
        f"Second-order effects:\n{second_json}\n\n"
        "Deliver the historian's verdict as JSON."
    )

    raw = llm.invoke(prompt, system=system)
    try:
        parsed = parse_json_response(raw, context="verdict")
    except Exception:
        log.warning("Node [verdict] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON object, nothing else.",
            system=system,
        )
        parsed = parse_json_response(raw2, context="verdict-retry")

    score = parsed.get("verdict_score", "chaotic").lower()
    if score not in ("positive", "negative", "chaotic"):
        score = "chaotic"

    log.info("Node [verdict] DONE | score=%s", score)
    return {
        "verdict": parsed.get("verdict", ""),
        "verdict_score": score,
    }
