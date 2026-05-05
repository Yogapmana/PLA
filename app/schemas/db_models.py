"""
Pydantic schemas for database-related API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ─── User Schemas ─────────────────────────────────────────────────────────────


class UserCreate(BaseModel):
    """Request to create a new user."""

    name: str = Field(..., min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    learning_style: Optional[str] = Field(
        default=None,
        description="visual, auditory, kinesthetic, reading_writing",
    )
    knowledge_level: Optional[str] = Field(
        default=None,
        description="beginner, intermediate, advanced, expert",
    )
    preferences: Optional[dict] = None


class UserUpdate(BaseModel):
    """Request to update user preferences."""

    learning_style: Optional[str] = None
    knowledge_level: Optional[str] = None
    preferences: Optional[dict] = None


class UserResponse(BaseModel):
    """User profile response."""

    id: str
    name: str
    email: Optional[str] = None
    learning_style: Optional[str] = None
    knowledge_level: Optional[str] = None
    preferences: Optional[dict] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Roadmap DB Schemas ──────────────────────────────────────────────────────


class RoadmapDBResponse(BaseModel):
    """Roadmap stored in database."""

    id: str
    user_id: str
    goal: str
    duration: str
    level: str
    hours_per_day: float
    content: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Progress Schemas ─────────────────────────────────────────────────────────


class ProgressUpdate(BaseModel):
    """Request to update progress for a topic."""

    topic_id: Optional[str] = None
    status: str = Field(
        default="in_progress",
        description="in_progress, completed, skipped",
    )
    notes: Optional[str] = None
    time_spent_hours: float = Field(default=0.0, ge=0.0)


class ProgressSummary(BaseModel):
    """Progress summary for a user."""

    user_id: str
    total_topics: int = 0
    completed_topics: int = 0
    completion_percent: float = 0.0
    total_study_hours: float = 0.0
    streak_days: int = 0
    weak_areas: List[str] = Field(default_factory=list)


# ─── Quiz DB Schemas ─────────────────────────────────────────────────────────


class QuizSubmit(BaseModel):
    """Request to submit quiz answers and save results."""

    user_id: str
    topic_name: str
    level: str = "beginner"
    total_questions: int
    correct_answers: int
    quiz_content: Optional[str] = None
    user_answers: Optional[str] = None
    topic_id: Optional[str] = None


class QuizAttemptResponse(BaseModel):
    """Quiz attempt from database."""

    id: str
    topic_name: str
    level: str
    total_questions: int
    correct_answers: int
    score_percent: float
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Study Session Schemas ───────────────────────────────────────────────────


class StudySessionCreate(BaseModel):
    """Request to log a study session."""

    user_id: str
    duration_hours: float = Field(..., ge=0.0)
    notes: Optional[str] = None


class StudySessionResponse(BaseModel):
    """Study session from database."""

    id: str
    duration_hours: float
    notes: Optional[str] = None
    started_at: datetime

    model_config = {"from_attributes": True}
