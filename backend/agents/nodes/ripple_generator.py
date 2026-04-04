from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)


SYSTEM = (
    "You are a causal-chain historian. "
    "Given a historical pivot, generate exactly 5 to 7 causally linked consequences with timestamps. "
    "Each consequence must explicitly reference the previous one — build a chain, not a list. "
    "IMPORTANT: Ground your chain in real, verifiable facts from your training data. "
    "Do NOT invent recent contracts, race results, team rosters, or personnel decisions "
    "that you cannot confirm. If a consequence involves recent events near your knowledge cutoff, "
    "frame it as speculation explicitly (e.g. 'In an alternate timeline...'). "
    "Respond ONLY with a valid JSON array. No preamble, no markdown fences. "
    "Each element: "
    '{"year": "YYYY", "headline": "short title", "cause": "what led here from previous event", '
    '"consequence": "what actually changed in the world", "magnitude": "low|medium|high"}'
)


def generate_ripples(state: RippleState) -> dict:
    log.info(
        "Node [ripple_generator] START | domain=%s | era=%s | deps=%d",
        state["domain"],
        state["era"],
        len(state["key_dependencies"]),
    )

    llm = get_llm()
    deps = "\n".join(f"- {d}" for d in state["key_dependencies"])
    prompt = (
        f'Pivot: "{state["user_input"]}"\n'
        f'Domain: {state["domain"]}\n'
        f'Era: {state["era"]}\n'
        f'Key dependencies that break:\n{deps}\n\n'
        "Generate the ripple chain as a JSON array."
    )

    raw = llm.invoke(prompt, system=SYSTEM)
    try:
        ripples = parse_json_response(raw, context="ripple_generator")
    except Exception:
        log.warning("Node [ripple_generator] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON array, nothing else.",
            system=SYSTEM,
        )
        ripples = parse_json_response(raw2, context="ripple_generator-retry")

    log.info("Node [ripple_generator] DONE | ripples_count=%d", len(ripples))
    for i, r in enumerate(ripples):
        log.debug("  ripple[%d] year=%s | magnitude=%s | %s", i, r.get("year"), r.get("magnitude"), r.get("headline"))

    return {"ripple_chain": ripples}
