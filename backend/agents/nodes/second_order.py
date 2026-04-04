import json

from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)


SYSTEM = (
    "You are a lateral-thinking analyst specialising in unexpected civilisational ripples. "
    "For each event in a causal chain, generate ONE non-obvious downstream effect — "
    "the kind that makes people say 'I never thought of that'. "
    "Think culturally, technologically, linguistically, biologically, psychologically. "
    "Avoid the obvious political or military consequences — those are already covered. "
    "Respond ONLY with a valid JSON array parallel to the input chain. No preamble, no markdown fences. "
    'Each element: {"ripple_index": 0, "effect": "one-sentence unexpected downstream effect"}'
)


def generate_second_order(state: RippleState) -> dict:
    chain_len = len(state["ripple_chain"])
    log.info("Node [second_order] START | processing %d ripples", chain_len)

    llm = get_llm()
    chain_json = json.dumps(state["ripple_chain"], indent=2)
    prompt = (
        f'Original pivot: "{state["user_input"]}"\n\n'
        f"Ripple chain:\n{chain_json}\n\n"
        "For each ripple, provide one unexpected second-order effect as a JSON array."
    )

    raw = llm.invoke(prompt, system=SYSTEM)
    try:
        effects = parse_json_response(raw, context="second_order")
    except Exception:
        log.warning("Node [second_order] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON array, nothing else.",
            system=SYSTEM,
        )
        effects = parse_json_response(raw2, context="second_order-retry")

    log.info("Node [second_order] DONE | effects_count=%d", len(effects))
    return {"second_order_effects": effects}
