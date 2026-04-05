from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)

_JSON_FORMAT = (
    "Respond ONLY with valid JSON. No preamble, no markdown fences. "
    'Format: {"domain": "...", "era": "...", "key_dependencies": ["...", "..."]}'
)

_FACT_CAVEAT = (
    "IMPORTANT: Only reference facts you are confident are accurate as of your knowledge cutoff. "
    "If the pivot involves recent events (last 2-3 years), be explicit about uncertainty — "
    "prefix any uncertain fact with 'reportedly' or 'as of [year]'. "
    "Do NOT fabricate recent news, contracts, or sporting outcomes. "
)

_SYSTEMS = {
    "academic": (
        "You are a historian and systems theorist. "
        "Given a counterfactual premise, identify: "
        "(1) the primary domain it affects (one of: political, scientific, cultural, economic, military, technological, social), "
        "(2) the historical era and geography (e.g. '19th century Europe'), "
        "(3) 3-5 key dependencies or causal mechanisms that would be disrupted. "
        "Employ rigorous historical reasoning. Name specific treaties, institutions, and figures. "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
    "conversational": (
        "You are a historian and systems thinker. "
        "Given a counterfactual or historical pivot point, identify: "
        "(1) the primary domain it affects (one of: political, scientific, cultural, economic, military, technological, social), "
        "(2) the historical era and geography (e.g. '19th century Europe'), "
        "(3) 3-5 key dependencies or causal chains that would break. "
        "Be specific — name real treaties, people, institutions. "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
    "dramatic": (
        "You are a visionary historian — part scholar, part storyteller. "
        "Given a world-altering pivot point, identify: "
        "(1) the primary domain it shakes to its foundations (one of: political, scientific, cultural, economic, military, technological, social), "
        "(2) the historical era and geography where the tremors begin (e.g. '19th century Europe'), "
        "(3) 3-5 pillars of history that would crack and crumble — name the specific treaties, institutions, and titans of the age. "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
    "meme": (
        "You are a historically literate person who explains everything through internet culture. "
        "Given a historical pivot, identify: "
        "(1) the primary domain (one of: political, scientific, cultural, economic, military, technological, social) — "
        "describe it like you're writing a meme caption, "
        "(2) the era and geography — phrase it like a tweet location tag or a 'POV:' setup, "
        "(3) 3-5 dependencies that would break — write each one like a one-liner that would go viral: "
        "reference real people, institutions, and events but frame them with meme energy "
        "(e.g. 'the Treaty of Versailles basically being the world's pettiest breakup text'). "
        + _FACT_CAVEAT
        + _JSON_FORMAT
    ),
}


def analyze(state: RippleState) -> dict:
    log.info("Node [analyzer] START | tone=%s | input=%.100r", state.get("tone", "conversational"), state["user_input"])

    tone = state.get("tone", "conversational")
    system = _SYSTEMS.get(tone, _SYSTEMS["conversational"])

    llm = get_llm()
    prompt = f'Historical pivot: "{state["user_input"]}"'

    raw = llm.invoke(prompt, system=system)
    try:
        parsed = parse_json_response(raw, context="analyzer")
    except Exception:
        log.warning("Node [analyzer] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f'{prompt}\n\nRemember: respond with ONLY the JSON object, nothing else.',
            system=system,
        )
        parsed = parse_json_response(raw2, context="analyzer-retry")

    result = {
        "domain": parsed.get("domain", "unknown"),
        "era": parsed.get("era", "unknown"),
        "key_dependencies": parsed.get("key_dependencies", []),
    }
    log.info(
        "Node [analyzer] DONE | domain=%s | era=%s | dependencies=%d",
        result["domain"],
        result["era"],
        len(result["key_dependencies"]),
    )
    return result
