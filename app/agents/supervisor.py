"""
Supervisor Agent — orchestrates the multi-agent system.

Uses langgraph_supervisor to create a hierarchical multi-agent workflow
where the Supervisor decides which specialized agent handles each request.

Architecture:
    User → Supervisor → [Planner | Researcher | Tutor] → Response
"""

import logging
from langchain_groq import ChatGroq
from langgraph_supervisor import create_supervisor

from app.config import config
from app.agents.planner import create_planner_agent
from app.agents.researcher import create_researcher_agent
from app.agents.tutor import create_tutor_agent

logger = logging.getLogger(__name__)


def create_pla_supervisor():
    """
    Create the PLA multi-agent supervisor workflow.

    The Supervisor orchestrates three specialized agents:
    1. **planner** — Roadmap, schedule, and adaptive planning
    2. **researcher** — Learning resource search and curation
    3. **tutor** — Quiz generation and RAG-based tutoring

    Returns:
        A compiled LangGraph workflow ready to .invoke() or .stream()
    """
    logger.info("Initializing PLA Multi-Agent System...")

    # Create the supervisor's LLM
    supervisor_model = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.3,  # Lower temp for more consistent routing
    )

    # Create specialized agents
    planner = create_planner_agent()
    researcher = create_researcher_agent()
    tutor = create_tutor_agent()

    logger.info("Specialized agents created: planner, researcher, tutor")

    # Get supervisor system prompt
    supervisor_prompt = config.get_persona_prompt("supervisor")

    # Create the supervisor workflow using langgraph-supervisor
    workflow = create_supervisor(
        agents=[planner, researcher, tutor],
        model=supervisor_model,
        prompt=supervisor_prompt,
    )

    # Compile the workflow
    app = workflow.compile()

    logger.info("PLA Supervisor workflow compiled successfully")
    return app


# Module-level cached instance
_supervisor_app = None


def get_supervisor():
    """
    Get or create the singleton supervisor instance.

    Lazy-initializes the supervisor on first call.
    Subsequent calls return the cached instance.
    """
    global _supervisor_app
    if _supervisor_app is None:
        _supervisor_app = create_pla_supervisor()
    return _supervisor_app


def invoke_supervisor(message: str, user_id: str = "default_user", chat_history: list = None) -> dict:
    """
    Invoke the supervisor with a user message and history.

    Args:
        message: The user's message/request
        user_id: User identifier
        chat_history: List of previous messages [{"role": "user"/"assistant", "content": "..."}]

    Returns:
        dict with 'response' (str) and 'agent_used' (str)
    """
    app = get_supervisor()
    
    messages = []
    if chat_history:
        for msg in chat_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
            
    # Add the current message
    messages.append({"role": "user", "content": message})

    result = app.invoke({
        "messages": messages
    })

    # Extract the final response from messages
    messages = result.get("messages", [])
    if messages:
        last_message = messages[-1]
        response_content = (
            last_message.content
            if hasattr(last_message, "content")
            else str(last_message)
        )

        # Try to determine which agent was used
        agent_used = "supervisor"
        for msg in reversed(messages):
            if hasattr(msg, "name") and msg.name in ("planner", "researcher", "tutor"):
                agent_used = msg.name
                break

        return {
            "response": response_content,
            "agent_used": agent_used,
        }

    return {
        "response": "Maaf, tidak ada respons dari agent. Silakan coba lagi.",
        "agent_used": "supervisor",
    }
