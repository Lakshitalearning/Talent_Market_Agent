from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from analysis_nodes import analyse, write_brief
from nodes import ask_user, check_request
from search_nodes import broaden_search, fetch_jobs, plan_search, route_after_fetch
from state import AgentState


def route_after_check(state: AgentState) -> str:
    if not state["is_clear"] and state.get("questions") and not state.get("asked_user"):
        return "ask_user"
    return "plan_search"


builder = StateGraph(AgentState)
builder.add_node("check_request", check_request)
builder.add_node("ask_user", ask_user)
builder.add_node("plan_search", plan_search)
builder.add_node("fetch_jobs", fetch_jobs)
builder.add_node("broaden_search", broaden_search)
builder.add_node("analyse", analyse)
builder.add_node("write_brief", write_brief)

builder.add_edge(START, "check_request")
builder.add_conditional_edges("check_request", route_after_check,
                              {"ask_user": "ask_user", "plan_search": "plan_search"})
builder.add_edge("ask_user", "check_request")
builder.add_edge("plan_search", "fetch_jobs")
builder.add_conditional_edges("fetch_jobs", route_after_fetch,
                              {"broaden_search": "broaden_search", "done": "analyse"})
builder.add_edge("broaden_search", "fetch_jobs")
builder.add_edge("analyse", "write_brief")
builder.add_edge("write_brief", END)

graph = builder.compile(checkpointer=MemorySaver())