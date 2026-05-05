"""
Tool: generate_quiz

Tutor Agent tool — generates interactive, personalized quizzes
by calling Groq LLM with specialized quiz prompts.
"""

from typing import Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage


@tool
def generate_quiz(
    topic: str,
    level: str = "beginner",
    num_questions: int = 5,
    quiz_type: str = "mixed",
    user_weak_areas: Optional[str] = None,
) -> str:
    """Generate an interactive quiz for a learning topic.

    Creates personalized quiz questions with multiple types (MCQ, True/False,
    Fill-in-blank, Code Challenge) adapted to the user's knowledge level.
    Each question includes the answer and a detailed explanation.

    Args:
        topic: The topic to create quiz questions for
        level: Knowledge level — beginner, intermediate, advanced, expert
        num_questions: Number of questions to generate (1-20, default: 5)
        quiz_type: Question type — mcq, true_false, fill_blank, code_challenge, mixed
        user_weak_areas: Optional comma-separated weak areas to focus on

    Returns:
        A complete quiz with numbered questions, answer options,
        correct answers, detailed explanations, and key concepts tested.
    """
    from app.config import config

    prompt_template = config.get_prompt("quiz_generation", "base")
    if not prompt_template:
        return "Error: Quiz generation prompt template not found."

    formatted_prompt = prompt_template.format(
        topic=topic,
        level=level,
        num_questions=num_questions,
        quiz_type=quiz_type,
        weak_areas=user_weak_areas or "none specified",
    )

    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.5,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah expert assessment designer. "
            "Buat quiz interaktif dengan soal yang relevan dan berkualitas. "
            "Setiap soal harus memiliki jawaban benar dan penjelasan detail. "
            "Respond dalam bahasa Indonesia."
        )),
        HumanMessage(content=formatted_prompt),
    ]

    response = llm.invoke(messages)
    return response.content
