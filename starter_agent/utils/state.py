from langgraph.graph import add_messages,MessagesState
from langchain_core.messages import BaseMessage
from typing import TypedDict,Annotated,Sequence

class AgentState(TypedDict):
    messages:Annotated[Sequence[BaseMessage],add_messages]