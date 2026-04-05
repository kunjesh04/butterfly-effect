from langgraph.graph import END, StateGraph

from backend.agents.nodes.analyzer import analyze
from backend.agents.nodes.ripple_generator import generate_ripples
from backend.agents.nodes.validator import validate_ripples
from backend.agents.nodes.second_order import generate_second_order
from backend.agents.nodes.verdict import generate_verdict
from backend.agents.state import RippleState


def build_graph():
    graph = StateGraph(RippleState)

    graph.add_node("analyzer", analyze)
    graph.add_node("ripple_generator", generate_ripples)
    graph.add_node("validator", validate_ripples)
    graph.add_node("second_order", generate_second_order)
    graph.add_node("verdict", generate_verdict)

    graph.set_entry_point("analyzer")
    graph.add_edge("analyzer", "ripple_generator")
    graph.add_edge("ripple_generator", "validator")
    graph.add_edge("validator", "second_order")
    graph.add_edge("second_order", "verdict")
    graph.add_edge("verdict", END)

    return graph.compile()


ripple_graph = build_graph()
