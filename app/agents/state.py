"""
Shared state definition for the LangGraph multi-agent system.

Defines the AgentState TypedDict used across all agents in the graph.
"""

from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
from langgraph.graph import add_messages
from langchain_core.messages import AnyMessage


class AgentState(TypedDict):
    """
    Shared state for the multi-agent system.

    This state is passed between the Supervisor and all specialized agents.
    Messages are accumulated using the add_messages reducer.
    """

    # Core message history — accumulated across agent calls
    messages: Annotated[list[AnyMessage], add_messages]

    # Optional context fields
    user_id: Optional[str]
    current_topic: Optional[str]
    knowledge_level: Optional[str]
    learning_style: Optional[str]
