import json

from langchain_core.runnables import RunnableConfig
from fact_checker_agent.agent_states.state import AgentState
from langchain_core.messages import HumanMessage
from fact_checker_agent.utils.models import get_model


async def decomposing_node(state: AgentState, config: RunnableConfig):
    """
    The decomposing node is responsible for extracting data from the search results and
    decomposing the claim into parts that are supported (true) and unsupported or refuted (false),
    then synthesizing a final overall assessment (whole truth).
    """

    current_step = next((step for step in state["steps"] if step["status"] == "pending"), None)

    if current_step is None:
        raise ValueError("No current step")

    if current_step["type"] != "search":
        raise ValueError("Current step is not of type search")
    
    system_message = f"""
        This step was just executed: {json.dumps(current_step)}

        This is the result of the search:

       Please extract all relevant data from the search results, including key facts and reference links.
        Instead of summarizing, decompose the claim into two parts:
        
        1. **true**: Components that are supported by the evidence.
        2. **false**: Components that are unsupported or contradicted by the evidence.
        
        Then, combine these findings into a final assessment labeled as **whole truth** that synthesizes your overall analysis.
        
        Return your output exactly in the following format (without any additional commentary):

        true: <supported claim text>
        false: <unsupported claim text>
        whole truth: <final overall assessment>

        **Constraints:**
        - Do not include any extraneous information outside the required keys.
        - Adhere strictly to the format provided.
        - Do not answer the user's query or include any further analysis beyond the three keys.
        - If any section has no content, still include the key followed by a blank value.
        
        Use markdown formatting with inline references and list the full reference links at the end.
        For example:
        This is a sentence with a reference to a source [source 1][1] and another reference [source 2][2].

        [1]: http://example.com/source1 "Title of Source 1"
        [2]: http://example.com/source2 "Title of Source 2"
        """

    response = await get_model(state).ainvoke([
        state["messages"][0],
        HumanMessage(
            content=system_message
        )
    ], config)

    current_step["result"] = response.content
    current_step["search_result"] = None
    current_step["status"] = "complete"
    current_step["updates"] = [*current_step["updates"], "Done."]

    next_step = next((step for step in state["steps"] if step["status"] == "pending"), None)
    if next_step:
        next_step["updates"] = ["Searching the web..."]

    return state