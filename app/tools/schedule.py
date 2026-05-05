"""
Tool: create_schedule

Planner Agent tool — converts a roadmap into daily/weekly study schedules
by calling Groq LLM.
"""

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage


@tool
def create_schedule(
    roadmap: str,
    hours_per_day: float = 2.0,
    preferred_time: str = "pagi",
) -> str:
    """Create a daily/weekly study schedule from a learning roadmap.

    Converts a roadmap into concrete, actionable daily tasks and
    weekly milestones tailored to the user's available time.

    Args:
        roadmap: The learning roadmap content to convert into a schedule
        hours_per_day: Study hours available per day (default: 2.0)
        preferred_time: Preferred study time — pagi, siang, sore, malam

    Returns:
        A structured daily/weekly schedule with specific tasks,
        weekly targets, review periods, and flexibility points.
    """
    from app.config import config

    prompt_template = config.get_prompt("schedule_creation", "base")
    if not prompt_template:
        return "Error: Schedule creation prompt template not found."

    formatted_prompt = prompt_template.format(
        roadmap=roadmap[:3000],  # Limit roadmap length
        hours_per_day=hours_per_day,
        preferred_time=preferred_time,
    )

    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.7,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah learning schedule designer. "
            "Buat jadwal belajar harian dan mingguan yang konkret dan realistis. "
            "Gunakan format tabel markdown. Respond dalam bahasa Indonesia."
        )),
        HumanMessage(content=formatted_prompt),
    ]

    response = llm.invoke(messages)
    return response.content
