"""
Planner Agent — responsible for roadmap, schedule, and adaptive planning.

Tools:
- generate_roadmap: Create personalized learning roadmaps
- create_schedule: Convert roadmaps to daily/weekly schedules
- adjust_plan: Adaptively adjust plans based on progress
"""

from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from app.config import config
from app.tools.roadmap import generate_roadmap
from app.tools.schedule import create_schedule
from app.tools.adaptive import adjust_plan


def create_planner_agent():
    """
    Create the Planner Agent using LangGraph's create_react_agent.

    The Planner handles:
    1. Dynamic roadmap generation
    2. Smart schedule creation
    3. Adaptive planning based on progress

    Returns:
        A compiled ReAct agent with planner tools
    """
    model = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.7,
    )

    system_prompt = config.get_persona_prompt("planner")

    planner = create_react_agent(
        model=model,
        tools=[generate_roadmap, create_schedule, adjust_plan],
        name="planner",
        prompt=system_prompt,
    )

    return planner
