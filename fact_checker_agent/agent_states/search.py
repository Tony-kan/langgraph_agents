import os
import textwrap
import json
#from langchain_core.tools import Tool
from tavily import TavilyClient
from langchain_community.tools.tavily_search import TavilySearchResults
from fact_checker_agent.agent_states.state import AgentState
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

from fact_checker_agent.utils.models import get_model

from datetime import datetime


async def search_node(state: AgentState, config: RunnableConfig):
    """
    The search node is responsible for searching the internet for information.
    """
    tavily_tool = TavilySearchResults(
        max_results=3,
        search_depth="advanced",
        include_answer=True,
        include_raw_content=True,
        include_images=True,
    )

    current_step = next((step for step in state["steps"] if step["status"] == "pending"), None)
    # current_step = next((step for step in state["steps"] if step.get("status") == "pending"), None)


    if current_step is None:
        raise ValueError("No step to search for")

    if current_step["type"] != "search":
        raise ValueError("Current step is not a search step")

    instructions = f"""
        This is a step in a series of steps that are being executed to answer the user's query.
        These are all of the steps: {json.dumps(state["steps"])}

        You are responsible for carrying out the step: {json.dumps(current_step)}

        The current date is {datetime.now().strftime("%Y-%m-%d")}.

        This is what you need to search for, please come up with a good search query: {current_step["description"]}
        """
    model = get_model(state).bind_tools(
        [tavily_tool],
        tool_choice=tavily_tool.name
    )

    response = await model.ainvoke([
        HumanMessage(
            content=instructions
        )
    ], config)

    tool_msg = tavily_tool.invoke(response.tool_calls[0])

    current_step["search_result"] = json.loads([tool_msg.content,wp.page])
    current_step["updates"] = [*current_step["updates"],"Extracting information..."]

    return state