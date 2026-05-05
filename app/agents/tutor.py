"""
Tutor Agent — responsible for quizzes and RAG-based tutoring.

Tools:
- generate_quiz: Create adaptive interactive quizzes
- rag_tutor_query: Answer questions from uploaded documents (RAG)
"""

from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from app.config import config
from app.tools.quiz import generate_quiz
from app.tools.rag import rag_tutor_query


def create_tutor_agent():
    """
    Create the Tutor Agent using LangGraph's create_react_agent.

    The Tutor handles:
    1. Generating interactive quizzes (MCQ, True/False, Fill-blank, Code Challenge)
    2. Answering questions via RAG using uploaded study documents
    3. Explaining concepts adapted to the user's level and learning style

    Returns:
        A compiled ReAct agent with tutor tools
    """
    model = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.6,
    )

    system_prompt = config.get_persona_prompt("tutor")

    tutor = create_react_agent(
        model=model,
        tools=[generate_quiz, rag_tutor_query],
        name="tutor",
        prompt=system_prompt,
    )

    return tutor
