"""
Tool: generate_roadmap

Planner Agent tool — creates a personalized learning roadmap
by calling Groq LLM with a specialized prompt.
"""

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage


@tool
def generate_roadmap(goal: str, duration: str, level: str, hours_per_day: float = 2.0) -> str:
    """Generate a personalized learning roadmap.

    Creates a structured, week-by-week learning plan based on the user's
    goal, available time, and current knowledge level.

    Args:
        goal: What the user wants to achieve, e.g. 'Menjadi Backend Developer'
        duration: How long the user has, e.g. '3 bulan'
        level: Current knowledge level — beginner, intermediate, advanced, expert
        hours_per_day: Study hours available per day (default: 2.0)

    Returns:
        A structured roadmap with weekly topics, sub-topics, time estimates,
        and milestone checkpoints.
    """
    from app.config import config

    prompt_template = config.get_prompt("roadmap_generation", "base")
    if not prompt_template:
        return "Error: Roadmap generation prompt template not found."

    formatted_prompt = prompt_template.format(
        goal=goal,
        duration=duration,
        level=level,
        hours_per_day=hours_per_day,
    )

    # Call Groq LLM directly to generate the roadmap
    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.7,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah curriculum designer expert. "
            "Buat roadmap belajar yang terstruktur, realistis, dan actionable. "
            "Gunakan format tabel markdown. Selalu respond dalam bahasa Indonesia."
        )),
        HumanMessage(content=formatted_prompt),
    ]

    response = llm.invoke(messages)
    return response.content
