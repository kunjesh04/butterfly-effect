from backend.agents.state import RippleState
from backend.llms.factory import get_llm
from backend.logger import get_logger
from backend.utils import parse_json_response

log = get_logger(__name__)


SYSTEM = (
    "You are a historian and systems thinker. "
    "Given a counterfactual or historical pivot point, identify: "
    "(1) the primary domain it affects (one of: political, scientific, cultural, economic, military, technological, social), "
    "(2) the historical era and geography (e.g. '19th century Europe'), "
    "(3) 3-5 key dependencies or causal chains that would break. "
    "Be specific — name real treaties, people, institutions. "
    "IMPORTANT: Only reference facts you are confident are accurate as of your knowledge cutoff. "
    "If the pivot involves recent events (last 2-3 years), be explicit about uncertainty — "
    "prefix any uncertain fact with 'reportedly' or 'as of [year]'. "
    "Do NOT fabricate recent news, contracts, or sporting outcomes. "
    "Respond ONLY with valid JSON. No preamble, no markdown fences. "
    'Format: {"domain": "...", "era": "...", "key_dependencies": ["...", "..."]}'
)


def analyze(state: RippleState) -> dict:
    log.info("Node [analyzer] START | input=%.100r", state["user_input"])

    llm = get_llm()
    prompt = f'Historical pivot: "{state["user_input"]}"'

    raw = llm.invoke(prompt, system=SYSTEM)
    try:
        parsed = parse_json_response(raw, context="analyzer")
    except Exception:
        log.warning("Node [analyzer] JSON parse failed, retrying with stricter prompt")
        raw2 = llm.invoke(
            f'{prompt}\n\nRemember: respond with ONLY the JSON object, nothing else.',
            system=SYSTEM,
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
