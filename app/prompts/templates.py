"""
Prompt template helpers.

Provides convenience functions for accessing and formatting prompt templates
from the YAML configuration.
"""

from app.config import config


def get_roadmap_prompt(goal: str, duration: str, level: str, hours_per_day: float) -> str:
    """Format the roadmap generation prompt."""
    return config.format_prompt(
        "roadmap_generation", "base",
        goal=goal, duration=duration, level=level, hours_per_day=hours_per_day,
    )


def get_schedule_prompt(roadmap: str, hours_per_day: float, preferred_time: str) -> str:
    """Format the schedule creation prompt."""
    return config.format_prompt(
        "schedule_creation", "base",
        roadmap=roadmap, hours_per_day=hours_per_day, preferred_time=preferred_time,
    )


def get_adaptive_prompt(
    user_id: str, current_progress: str, target_progress: str, trend_analysis: str
) -> str:
    """Format the adaptive planning prompt."""
    return config.format_prompt(
        "adaptive_planning", "base",
        user_id=user_id,
        current_progress=current_progress,
        target_progress=target_progress,
        trend_analysis=trend_analysis,
    )


def get_resource_prompt(topic: str, level: str, format_preference: str) -> str:
    """Format the resource search prompt."""
    return config.format_prompt(
        "resource_search", "base",
        topic=topic, level=level, format_preference=format_preference,
    )


def get_quiz_prompt(
    topic: str, level: str, num_questions: int, quiz_type: str, weak_areas: str
) -> str:
    """Format the quiz generation prompt."""
    return config.format_prompt(
        "quiz_generation", "base",
        topic=topic, level=level, num_questions=num_questions,
        quiz_type=quiz_type, weak_areas=weak_areas,
    )


def get_rag_prompt(question: str, current_topic: str, context: str) -> str:
    """Format the RAG tutor query prompt."""
    return config.format_prompt(
        "rag_query", "base",
        question=question, current_topic=current_topic, context=context,
    )


def get_tutoring_prompt(
    student_question: str, context: str, knowledge_level: str
) -> str:
    """Format the tutoring prompt."""
    return config.format_prompt(
        "tutoring", "base",
        student_question=student_question,
        context=context,
        knowledge_level=knowledge_level,
    )
