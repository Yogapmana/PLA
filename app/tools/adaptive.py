"""
Tool: adjust_plan

Planner Agent tool — detects deviations from the learning plan
and adjusts schedules adaptively by calling Groq LLM.
"""

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage


@tool
def adjust_plan(
    user_id: str,
    current_progress: str,
    target_progress: str,
    trend_analysis: str = "",
) -> str:
    """Analyze progress and adaptively adjust the learning plan.

    Detects whether the user is on-track, behind, or ahead of schedule,
    then adjusts the plan accordingly with actionable recommendations.

    Args:
        user_id: Unique user identifier
        current_progress: Description of current progress (e.g. '40% — Minggu 3 selesai')
        target_progress: Expected target progress (e.g. '50% — Seharusnya di Minggu 4')
        trend_analysis: Optional trend data (e.g. 'skip 2 hari terakhir')

    Returns:
        Adaptive insight with adjusted schedule, recommendations,
        and specific action items.
    """
    from app.config import config

    prompt_template = config.get_prompt("adaptive_planning", "base")
    if not prompt_template:
        return "Error: Adaptive planning prompt template not found."

    formatted_prompt = prompt_template.format(
        user_id=user_id,
        current_progress=current_progress,
        target_progress=target_progress,
        trend_analysis=trend_analysis or "Tidak ada data trend",
    )

    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.7,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah adaptive learning analyst. "
            "Analisis progress belajar pengguna dan berikan insight yang actionable. "
            "Sesuaikan rencana berdasarkan kondisi nyata. Respond dalam bahasa Indonesia."
        )),
        HumanMessage(content=formatted_prompt),
    ]

    response = llm.invoke(messages)
    return response.content
