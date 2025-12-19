from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.planner import planner_node
from app.agents.executor import executor_node
from app.agents.critic import critic_node
from app.agents.summary import summary_node

def should_continue(state: AgentState):
    if state.get("approved"):
        return "summary"

    if state.get("revision_count", 0) >= 3:
        return "summary"

    return "planner"

def create_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("critic", critic_node)
    workflow.add_node("summary", summary_node)

    workflow.set_entry_point("planner")

    workflow.add_edge("planner", "executor")
    workflow.add_edge("executor", "critic")
    workflow.add_conditional_edges(
        "critic", 
        should_continue, 
        {"summary": "summary", "planner": "planner"}
    )
    workflow.add_edge("summary", END)
    return workflow.compile()
