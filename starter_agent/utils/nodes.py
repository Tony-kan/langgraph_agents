from functools import lru_cache
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_deepseek import ChatDeepSeek
from starter_agent.utils.tools import tools
from langgraph.prebuilt import ToolNode

@lru_cache(maxsize=4)
def _get_model(model_name:str):
    if model_name == "gpt-3.5-turbo":
        model =ChatOpenAI(temperature=0,model_name=model_name)
    elif model_name  == "gpt-4o":
        model = ChatOpenAI(temperature=0,model_name=model_name)
    elif model_name == "claude-3-sonnet-20240229":
        model = ChatAnthropic(temperature=0,model_name=model_name)
    elif model_name == "llama3":
        model = ChatOllama(temperature=0,model_name=model_name)
    elif model_name == "deepseek-r1:latest":
        model = ChatDeepSeek(temperature=0,model_name=model_name)
    else:
        raise ValueError(f"Model {model_name} not supported")
    
    
    
    model = model.bind_tools(tools)
    return model




# Define the function that determines whether to continue or not
def should_continue(state):
    messages = state["messages"]
    last_message = messages[-1]
    # If there are no tool calls, then we finish
    if not last_message.tool_calls:
        return "end"
    # Otherwise if there is, we continue
    else:
        return "continue"


system_prompt = """Be a helpful Assistantt"""

# Define the function that calls the model
def call_model(state,config):
    messages = state["messages"]
    messages = [{"role":"system","content":system_prompt}] + messages
    model_name = config.get('configurable',{}).get("model_name","gpt-3.5-turbo")
    model = _get_model(model_name)
    response = model.invoke(messages)
    return {"messages":[response]}


# Define the function to execute tools
tool_node = ToolNode(tools)