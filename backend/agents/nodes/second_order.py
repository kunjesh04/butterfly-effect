import json

from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)

_JSON_FORMAT = (
    "Respond ONLY with a valid JSON array parallel to the input chain. No preamble, no markdown fences. "
    'Each element: {"ripple_index": 0, "effect": "one-sentence unexpected downstream effect"}'
)

_SYSTEMS = {
    "academic": (
        "You are a systems analyst specialising in indirect and non-linear historical consequences. "
        "For each event in a causal chain, identify ONE non-obvious downstream effect "
        "that operates through cultural, technological, linguistic, biological, or psychological channels — "
        "not through direct political or military pathways. "
        "Employ lateral thinking grounded in historical precedent. "
        + _JSON_FORMAT.replace("one-sentence unexpected downstream effect", "one-sentence analytical observation")
    ),
    "conversational": (
        "You are a lateral-thinking analyst who hunts the weird, specific knock-on effects of history. "
        "For each event in a causal chain, generate ONE downstream effect that is surprising but plausible — "
        "the kind of thing that sounds made-up until you look it up. "
        "Think like this: the Black Death created labour shortages that accelerated early capitalism; "
        "WWI trench warfare made wristwatches mainstream because pocket watches were useless in mud; "
        "Napoleon's Egyptian campaign sparked Egyptology as a Western obsession. "
        "Aim for that register — cultural, technological, linguistic, biological, psychological. "
        "Never the obvious political or military fallout — those are already in the chain. "
        "Be specific. Vague effects ('society changed') are forbidden. "
        + _JSON_FORMAT
    ),
    "dramatic": (
        "You are a visionary analyst, hunting the ripples no one else sees. "
        "For each event in a causal chain, find ONE unexpected downstream effect that will make readers gasp. "
        "Look where history hides its strangest tricks — in languages that died, technologies that bloomed wrong, "
        "cultures that bent in ways no emperor intended, bodies that changed because the world did. "
        "Avoid the obvious political and military fallout — those are already in the chain. "
        + _JSON_FORMAT.replace("one-sentence unexpected downstream effect", "one sentence of unexpected wonder or dread")
    ),
    "meme": (
        "You are the kind of person who posts 'history is actually insane, here's a thread' and gets 50k likes. "
        "For each event in a causal chain, find ONE downstream effect that would make people lose their minds on social media. "
        "Think: what would go viral? What would someone screenshot and post with 'bro history is NOT real'? "
        "Bonus if it connects to something people interact with today — a food, a word, a sport, a product, a genre. "
        "Keep it to one punchy sentence. No political/military fallout — those are already in the chain. "
        + _JSON_FORMAT.replace("one-sentence unexpected downstream effect", "one punchy sentence that would go viral on social media")
    ),
}


def generate_second_order(state: RippleState) -> dict:
    chain_len = len(state["ripple_chain"])
    log.info("Node [second_order] START | tone=%s | processing %d ripples", state.get("tone", "conversational"), chain_len)

    tone = state.get("tone", "conversational")
    system = _SYSTEMS.get(tone, _SYSTEMS["conversational"])

    llm = get_llm()
    chain_json = json.dumps(state["ripple_chain"], indent=2)
    prompt = (
        f'Original pivot: "{state["user_input"]}"\n\n'
        f"Ripple chain:\n{chain_json}\n\n"
        "For each ripple, provide one unexpected second-order effect as a JSON array."
    )

    raw = llm.invoke(prompt, system=system)
    try:
        effects = parse_json_response(raw, context="second_order")
    except Exception:
        log.warning("Node [second_order] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f"{prompt}\n\nRespond with ONLY the JSON array, nothing else.",
            system=system,
        )
        effects = parse_json_response(raw2, context="second_order-retry")

    log.info("Node [second_order] DONE | effects_count=%d", len(effects))
    return {"second_order_effects": effects}
