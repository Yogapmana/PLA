"""
Pydantic models for Personal Learning Agent API.

Defines request/response schemas for all endpoints with validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


# ─── Enums ────────────────────────────────────────────────────────────────────


class KnowledgeLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class LearningStyle(str, Enum):
    VISUAL = "visual"
    AUDITORY = "auditory"
    KINESTHETIC = "kinesthetic"
    READING_WRITING = "reading_writing"


class QuizType(str, Enum):
    MCQ = "mcq"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    CODE_CHALLENGE = "code_challenge"
    MIXED = "mixed"


class ResourceFormat(str, Enum):
    ARTICLE = "article"
    VIDEO = "video"
    COURSE = "course"
    DOCUMENTATION = "documentation"
    BOOK = "book"
    ALL = "all"


# ─── Chat ─────────────────────────────────────────────────────────────────────


class ChatRequest(BaseModel):
    """Main chat endpoint request — sent to Supervisor agent."""

    message: str = Field(..., description="User message", min_length=1)
    user_id: Optional[str] = Field(default="default_user", description="User identifier")
    learning_context: Optional[dict] = Field(
        default=None,
        description="Optional context: goal, level, topic, etc.",
    )


class ChatResponse(BaseModel):
    """Chat endpoint response."""

    response: str = Field(..., description="Agent response")
    agent_used: Optional[str] = Field(
        default=None, description="Which agent handled the request"
    )


# ─── Roadmap ──────────────────────────────────────────────────────────────────


class RoadmapRequest(BaseModel):
    """Request to generate a learning roadmap."""

    goal: str = Field(..., description="Learning goal, e.g. 'Menjadi Backend Developer'")
    duration: str = Field(..., description="Duration, e.g. '3 bulan'")
    level: KnowledgeLevel = Field(
        default=KnowledgeLevel.BEGINNER, description="Current knowledge level"
    )
    hours_per_day: float = Field(
        default=2.0, description="Study hours per day", ge=0.5, le=16
    )


class RoadmapResponse(BaseModel):
    """Roadmap generation response."""

    roadmap: str = Field(..., description="Generated roadmap content")
    goal: str
    duration: str
    level: str


# ─── Schedule ─────────────────────────────────────────────────────────────────


class ScheduleRequest(BaseModel):
    """Request to create a study schedule from a roadmap."""

    roadmap_id: Optional[str] = Field(
        default=None,
        description="ID of existing roadmap to convert to schedule. If provided, roadmap content is ignored.",
    )
    roadmap: Optional[str] = Field(
        default=None,
        description="Roadmap content text (used if roadmap_id not provided)",
    )
    hours_per_day: float = Field(default=2.0, ge=0.5, le=16)
    preferred_time: str = Field(
        default="pagi",
        description="Preferred study time: pagi, siang, sore, malam",
    )


class ScheduleResponse(BaseModel):
    """Schedule creation response."""

    schedule: str = Field(..., description="Generated schedule content")
    roadmap_id: Optional[str] = Field(default=None, description="Associated roadmap ID")


# ─── Quiz ─────────────────────────────────────────────────────────────────────


class QuizRequest(BaseModel):
    """Request to generate an interactive quiz."""

    topic: str = Field(..., description="Quiz topic")
    level: KnowledgeLevel = Field(default=KnowledgeLevel.BEGINNER)
    num_questions: int = Field(default=5, ge=1, le=20)
    quiz_type: QuizType = Field(default=QuizType.MIXED)
    weak_areas: Optional[List[str]] = Field(
        default=None, description="Areas where user needs more practice"
    )
    user_id: Optional[str] = Field(
        default=None, description="User ID for fetching past questions to avoid repetition"
    )


class QuizResponse(BaseModel):
    """Quiz generation response."""

    quiz: str = Field(..., description="Generated quiz content")
    topic: str
    num_questions: int


# ─── Resources ────────────────────────────────────────────────────────────────


class ResourceRequest(BaseModel):
    """Request to search for learning resources."""

    topic: str = Field(..., description="Topic to search resources for")
    level: KnowledgeLevel = Field(default=KnowledgeLevel.BEGINNER)
    format_preference: ResourceFormat = Field(default=ResourceFormat.ALL)


class ResourceResponse(BaseModel):
    """Resource search response."""

    resources: str = Field(..., description="Curated resource list")
    topic: str


# ─── RAG ──────────────────────────────────────────────────────────────────────


class RAGUploadResponse(BaseModel):
    """Response after uploading a document to RAG."""

    success: bool
    message: str
    document_count: int = Field(default=0, description="Total documents in knowledge base")


class RAGQueryRequest(BaseModel):
    """Request to query the RAG tutor."""

    question: str = Field(..., description="Question about the study materials")
    current_topic: Optional[str] = Field(default="general")
    user_id: Optional[str] = Field(default="default_user")


class RAGQueryResponse(BaseModel):
    """RAG tutor query response."""

    answer: str = Field(..., description="AI-generated answer based on documents")
    sources_used: bool = Field(
        default=True, description="Whether document sources were used"
    )


# ─── Health ───────────────────────────────────────────────────────────────────


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    version: str = "2.0.0"
    model: str = ""
    agents: List[str] = Field(
        default=["supervisor", "planner", "researcher", "tutor"]
    )
