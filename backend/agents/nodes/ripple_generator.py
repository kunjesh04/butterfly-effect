from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)

_JSON_FORMAT = (
    "Respond ONLY with a valid JSON array. No preamble, no markdown fences. "
    "Each element: "
    '{"year": "YYYY", "headline": "short title", "cause": "what led here from previous event", '
    '"consequence": "what actually changed in the world", "magnitude": "low|medium|high"}'
)

_FACT_CAVEAT = (
    "IMPORTANT: Ground your chain in real, verifiable facts from your training data. "
    "Do NOT invent recent contracts, race results, team rosters, or personnel decisions "
    "that you cannot confirm. If a consequence involves recent events near your knowledge cutoff, "
    "frame it as speculation explicitly (e.g. 'In an alternate timeline...'). "
)

_SYSTEMS = {
    "academic": (
        "You are a causal-chain historian applying systems theory. "
        "Given a historical counterfactual, generate exactly 5 to 7 causally linked consequences with timestamps. "
        "Each consequence must explicitly build upon the previous, demonstrating rigorous causal logic. "
        "Prefer precise, scholarly language. Reference real institutions, publications, and figures. "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
    "conversational": (
        "You are a causal-chain historian with a talent for finding the non-obvious link. "
        "Given a historical pivot, generate exactly 5 to 7 causally linked consequences with timestamps. "
        "Each consequence must explicitly build on the previous — a chain, not a list. "
        "Make headlines punchy and specific, not bland newspaper-ese. "
        "At least one consequence should be genuinely counterintuitive: something a casual reader would not predict. "
        "Prefer the unexpected mechanism over the obvious one when both exist. "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
    "dramatic": (
        "You are a chronicler of civilisational turning points. "
        "Given a pivotal deviation from history, trace exactly 5 to 7 causally chained consequences across time. "
        "Each event must rise from the ruins of the last — a domino chain through the centuries. "
        "Make each headline vivid. Make each consequence feel inevitable in retrospect, yet astonishing. "
        + _FACT_CAVEAT
        + _JSON_FORMAT.replace("short title", "vivid, dramatic title")
        .replace("what actually changed in the world", "what changed in the world, told with weight")
    ),
    "meme": (
        "You are a historically knowledgeable Twitter/Reddit user explaining history as a viral thread. "
        "Given a historical pivot, generate exactly 5 to 7 causally linked consequences with timestamps. "
        "Each must build on the last — a domino thread, not a listicle. "
        "Write headlines like tweet titles or Reddit post headlines: punchy, lowercase-coded, maybe a bit unhinged. "
        "Causes and consequences should feel like replies in a thread — conversational, specific, slightly chaotic. "
        "Reference real events and people but frame them with internet energy "
        "(e.g. 'Napoleon doing the ultimate speedrun of 'how to lose an empire'). "
        "At least one consequence should be the kind of thing that would make someone reply 'wait this is actually real??'. "
        + _FACT_CAVEAT
        + _JSON_FORMAT.replace("short title", "punchy tweet-style title")
    ),
}


def generate_ripples(state: RippleState) -> dict:
    log.info(
        "Node [ripple_generator] START | tone=%s | domain=%s | era=%s | deps=%d",
        state.get("tone", "conversational"),
        state["domain"],
        state["era"],
        len(state["key_dependencies"]),
    )

    tone = state.get("tone", "conversational")
    system = _SYSTEMS.get(tone, _SYSTEMS["conversational"])

    llm = get_llm()
    deps = "\n".join(f"- {d}" for d in state["key_dependencies"])
    prompt = (
        f'Pivot: "{state["user_input"]}"\n'
        f'Domain: {state["domain"]}\n'
        f'Era: {state["era"]}\n'
        f'Key dependencies that break:\n{deps}\n\n'
        "Generate the ripple chain as a JSON array."
    )

    raw = llm.invoke(prompt, system=system)
    try:
        ripples = parse_json_response(raw, context="ripple_generator")
    except Exception:
        log.warning("Node [ripple_generator] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON array, nothing else.",
            system=system,
        )
        ripples = parse_json_response(raw2, context="ripple_generator-retry")

    log.info("Node [ripple_generator] DONE | ripples_count=%d", len(ripples))
    for i, r in enumerate(ripples):
        log.debug("  ripple[%d] year=%s | magnitude=%s | %s", i, r.get("year"), r.get("magnitude"), r.get("headline"))

    return {"ripple_chain": ripples}
