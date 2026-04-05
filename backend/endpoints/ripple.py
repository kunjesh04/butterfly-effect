import json
import time

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from backend.agents.graph import ripple_graph
from backend.models.schemas import RippleNode, RippleRequest, RippleResponse
from backend.logger import get_logger

log = get_logger(__name__)
router = APIRouter()

# Nodes whose on_chain_end events we care about
_PIPELINE_NODES = {"analyzer", "ripple_generator", "validator", "second_order", "verdict"}


async def _sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


async def _stream_pipeline(pivot: str, tone: str):
    """Yield SSE lines as each LangGraph node completes."""
    initial_state = {"user_input": pivot, "tone": tone}
    log.info("SSE stream START | pivot=%.80r | tone=%s", pivot, tone)
    t0 = time.perf_counter()

    try:
        async for event in ripple_graph.astream_events(initial_state, version="v2"):
            kind = event["event"]
            name = event.get("name", "")

            if kind == "on_chain_end" and name in _PIPELINE_NODES:
                output = event["data"].get("output") or {}

                if name == "analyzer":
                    yield await _sse_event({
                        "type": "analysis",
                        "domain": output.get("domain", ""),
                        "era": output.get("era", ""),
                        "key_dependencies": output.get("key_dependencies", []),
                    })

                elif name == "ripple_generator":
                    yield await _sse_event({
                        "type": "ripples",
                        "ripple_chain": output.get("ripple_chain", []),
                    })

                elif name == "validator":
                    yield await _sse_event({
                        "type": "validation",
                        "validation_notes": output.get("validation_notes", []),
                    })

                elif name == "second_order":
                    yield await _sse_event({
                        "type": "second_order",
                        "second_order_effects": output.get("second_order_effects", []),
                    })

                elif name == "verdict":
                    yield await _sse_event({
                        "type": "verdict",
                        "verdict": output.get("verdict", ""),
                        "verdict_score": output.get("verdict_score", "chaotic"),
                    })

            elif kind == "on_chain_error" and name in _PIPELINE_NODES:
                error_msg = str(event["data"].get("error", "Pipeline error"))
                log.error("SSE pipeline error | node=%s | error=%s", name, error_msg)
                yield await _sse_event({"type": "error", "message": error_msg})
                return

        elapsed = time.perf_counter() - t0
        log.info("SSE stream DONE | elapsed=%.2fs", elapsed)
        yield await _sse_event({"type": "done"})

    except Exception as e:
        log.error("SSE stream EXCEPTION | error=%s", e)
        yield await _sse_event({"type": "error", "message": str(e)})


@router.post("/ripple/stream")
async def stream_ripple(request: RippleRequest):
    """SSE endpoint — streams each pipeline node result as it completes."""
    return StreamingResponse(
        _stream_pipeline(request.pivot, request.tone),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/ripple", response_model=RippleResponse)
async def generate_ripple(request: RippleRequest):
    """Non-streaming endpoint — returns the full result at once. Used for branch calls."""
    log.info("POST /ripple | pivot=%.100r | tone=%s", request.pivot, request.tone)
    t0 = time.perf_counter()

    try:
        initial_state = {"user_input": request.pivot, "tone": request.tone}
        result = await ripple_graph.ainvoke(initial_state)
    except Exception as e:
        log.error("POST /ripple FAILED | error=%s", e)
        raise HTTPException(status_code=500, detail=str(e))

    elapsed = time.perf_counter() - t0

    validation_map = {
        n.get("ripple_index", i): n
        for i, n in enumerate(result.get("validation_notes", []))
    }

    ripples = []
    for i, node in enumerate(result["ripple_chain"]):
        second = (
            result["second_order_effects"][i]
            if i < len(result["second_order_effects"])
            else None
        )
        val = validation_map.get(i, {})
        ripples.append(
            RippleNode(
                year=str(node.get("year", "")),
                headline=node.get("headline", ""),
                cause=node.get("cause", ""),
                consequence=node.get("consequence", ""),
                magnitude=node.get("magnitude", "medium"),
                second_order=second.get("effect") if second else None,
                confidence=val.get("confidence"),
                verification_note=val.get("note"),
            )
        )

    log.info(
        "POST /ripple OK | domain=%s | era=%s | ripples=%d | verdict=%s | elapsed=%.2fs",
        result["domain"],
        result["era"],
        len(ripples),
        result["verdict_score"],
        elapsed,
    )
    return RippleResponse(
        pivot=request.pivot,
        domain=result["domain"],
        era=result["era"],
        ripples=ripples,
        verdict=result["verdict"],
        verdict_score=result["verdict_score"],
        tone=request.tone,
    )
