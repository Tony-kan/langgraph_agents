from typing import TypedDict,Literal

from langgraph.graph import StateGraph,END
from starter_agent.utils.nodes import call_model,tool_node,should_continue
from starter_agent.utils.state import AgentState

# Define the config 
class GraphConfig(TypedDict):
    model_name:Literal["gpt-3.5-turbo","gpt-4o","claude-3-sonnet-20240229","llama3:latest","deepseek-r1:latest"]


# Define a new graph
workflow = StateGraph(AgentState,config_schema=GraphConfig)


# Define the two nodes we will cycle between

workflow.add_node("fact_checker_agent",call_model)
workflow.add_node("search_web",tool_node)

workflow.set_entry_point("fact_checker_agent")

workflow.add_conditional_edges(
    "fact_checker_agent",
    should_continue,
    {
        "continue":"search_web",
        "end":END
    }
)

workflow.add_edge("search_web","fact_checker_agent")


graph = workflow.compile()
