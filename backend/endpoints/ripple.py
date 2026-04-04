import time

from fastapi import APIRouter, HTTPException

from backend.agents.graph import ripple_graph
from backend.models.schemas import RippleNode, RippleRequest, RippleResponse
from backend.logger import get_logger

log = get_logger(__name__)
router = APIRouter()


@router.post("/ripple", response_model=RippleResponse)
async def generate_ripple(request: RippleRequest):
    log.info("POST /ripple | pivot=%.100r", request.pivot)
    t0 = time.perf_counter()

    try:
        initial_state = {"user_input": request.pivot}
        result = await ripple_graph.ainvoke(initial_state)
    except Exception as e:
        log.error("POST /ripple FAILED | error=%s", e)
        raise HTTPException(status_code=500, detail=str(e))

    elapsed = time.perf_counter() - t0

    ripples = []
    for i, node in enumerate(result["ripple_chain"]):
        second = (
            result["second_order_effects"][i]
            if i < len(result["second_order_effects"])
            else None
        )
        ripples.append(
            RippleNode(
                year=str(node.get("year", "")),
                headline=node.get("headline", ""),
                cause=node.get("cause", ""),
                consequence=node.get("consequence", ""),
                magnitude=node.get("magnitude", "medium"),
                second_order=second.get("effect") if second else None,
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
    )
