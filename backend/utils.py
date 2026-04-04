"""Shared utilities for the Butterfly Effect backend."""
import json
import re

from backend.logger import get_logger

log = get_logger(__name__)

# Matches ```json ... ``` or ``` ... ``` with any surrounding whitespace
_FENCE_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


def extract_json(raw: str) -> str:
    """
    Return the JSON substring from a raw LLM response.

    Strategy (in order):
    1. If a markdown fence is present, extract its content.
    2. Slice from the first { or [ to the last } or ].
    3. Fall back to the stripped raw string.
    """
    # 1. Markdown fence
    match = _FENCE_RE.search(raw)
    if match:
        candidate = match.group(1).strip()
        if candidate:
            return candidate

    # 2. Find outermost JSON object or array
    starts = {"obj": raw.find("{"), "arr": raw.find("[")}
    ends   = {"obj": raw.rfind("}"), "arr": raw.rfind("]")}

    obj_valid = starts["obj"] != -1 and ends["obj"] != -1 and ends["obj"] > starts["obj"]
    arr_valid = starts["arr"] != -1 and ends["arr"] != -1 and ends["arr"] > starts["arr"]

    if obj_valid and arr_valid:
        # Pick whichever starts first
        if starts["obj"] < starts["arr"]:
            return raw[starts["obj"] : ends["obj"] + 1]
        else:
            return raw[starts["arr"] : ends["arr"] + 1]
    elif obj_valid:
        return raw[starts["obj"] : ends["obj"] + 1]
    elif arr_valid:
        return raw[starts["arr"] : ends["arr"] + 1]

    # 3. Last resort
    return raw.strip()


def parse_json_response(raw: str, context: str = "") -> any:
    """
    Parse JSON from a raw LLM response string.
    Raises json.JSONDecodeError if parsing fails after extraction.
    Logs the raw response on failure for debugging.
    """
    cleaned = extract_json(raw)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        log.error(
            "JSON parse failed%s | error=%s | raw_preview=%.300r",
            f" [{context}]" if context else "",
            e,
            raw,
        )
        raise
