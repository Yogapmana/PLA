"""
SQLAlchemy ORM models for Personal Learning Agent.

8 tables mapping to PRD sections 5.1–5.7:
- users           → User profiles and preferences
- roadmaps        → Generated learning roadmaps
- roadmap_topics  → Individual topics within a roadmap
- schedules       → Study schedules derived from roadmaps
- progress_entries→ Per-topic progress tracking (PRD 5.4)
- quiz_attempts   → Quiz scores and history (PRD 5.6)
- study_sessions  → Daily study time logs
- chat_history    → Conversation logs with agents
"""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    String,
    Text,
    Float,
    Integer,
    ForeignKey,
    DateTime,
    JSON,
    Index,
    func,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


# ─── Users ────────────────────────────────────────────────────────────────────


class User(Base):
    """User profile — stores learning preferences and context."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True)
    learning_style: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # visual, auditory, kinesthetic, reading_writing
    knowledge_level: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # beginner, intermediate, advanced, expert
    preferences: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    roadmaps: Mapped[List["Roadmap"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    progress_entries: Mapped[List["ProgressEntry"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    quiz_attempts: Mapped[List["QuizAttempt"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    study_sessions: Mapped[List["StudySession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    chat_messages: Mapped[List["ChatHistory"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    adaptation_logs: Mapped[List["AdaptationLog"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, name={self.name!r})"


# ─── Roadmaps ─────────────────────────────────────────────────────────────────


class Roadmap(Base):
    """Generated learning roadmap (PRD 5.1)."""

    __tablename__ = "roadmaps"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    goal: Mapped[str] = mapped_column(String(500))
    duration: Mapped[str] = mapped_column(String(50))
    level: Mapped[str] = mapped_column(String(20))
    hours_per_day: Mapped[float] = mapped_column(Float, default=2.0)
    content: Mapped[str] = mapped_column(Text)  # Full roadmap text from LLM
    status: Mapped[str] = mapped_column(
        String(20), default="active"
    )  # active, completed, archived
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="roadmaps")
    topics: Mapped[List["RoadmapTopic"]] = relationship(
        back_populates="roadmap", cascade="all, delete-orphan"
    )
    schedules: Mapped[List["Schedule"]] = relationship(
        back_populates="roadmap", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Roadmap(id={self.id!r}, goal={self.goal!r})"


# ─── Roadmap Topics ──────────────────────────────────────────────────────────


class RoadmapTopic(Base):
    """Individual topic within a roadmap — for granular progress tracking."""

    __tablename__ = "roadmap_topics"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    roadmap_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("roadmaps.id"), index=True
    )
    week_number: Mapped[int] = mapped_column(Integer)
    topic_name: Mapped[str] = mapped_column(String(300))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    estimated_hours: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )  # pending, in_progress, completed, skipped
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    # Relationships
    roadmap: Mapped["Roadmap"] = relationship(back_populates="topics")
    progress_entries: Mapped[List["ProgressEntry"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )
    quiz_attempts: Mapped[List["QuizAttempt"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"RoadmapTopic(id={self.id!r}, name={self.topic_name!r})"


# ─── Schedules ────────────────────────────────────────────────────────────────


class Schedule(Base):
    """Study schedule derived from a roadmap (PRD 5.3)."""

    __tablename__ = "schedules"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    roadmap_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("roadmaps.id"), index=True
    )
    content: Mapped[str] = mapped_column(Text)  # Full schedule text from LLM
    preferred_time: Mapped[str] = mapped_column(String(20), default="pagi")
    hours_per_day: Mapped[float] = mapped_column(Float, default=2.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    roadmap: Mapped["Roadmap"] = relationship(back_populates="schedules")

    def __repr__(self) -> str:
        return f"Schedule(id={self.id!r})"


# ─── Progress Entries ─────────────────────────────────────────────────────────


class ProgressEntry(Base):
    """Per-topic progress tracking (PRD 5.4)."""

    __tablename__ = "progress_entries"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    topic_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("roadmap_topics.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(20), default="in_progress"
    )  # in_progress, completed, skipped
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    time_spent_hours: Mapped[float] = mapped_column(Float, default=0.0)
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="progress_entries")
    topic: Mapped[Optional["RoadmapTopic"]] = relationship(
        back_populates="progress_entries"
    )

    __table_args__ = (
        Index("ix_progress_user_topic", "user_id", "topic_id"),
    )

    def __repr__(self) -> str:
        return f"ProgressEntry(id={self.id!r}, status={self.status!r})"


# ─── Quiz Attempts ────────────────────────────────────────────────────────────


class QuizAttempt(Base):
    """Quiz attempt record (PRD 5.6)."""

    __tablename__ = "quiz_attempts"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    topic_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("roadmap_topics.id"), nullable=True
    )
    topic_name: Mapped[str] = mapped_column(String(300))
    level: Mapped[str] = mapped_column(String(20))
    total_questions: Mapped[int] = mapped_column(Integer)
    correct_answers: Mapped[int] = mapped_column(Integer, default=0)
    score_percent: Mapped[float] = mapped_column(Float, default=0.0)
    quiz_content: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # Full quiz text
    user_answers: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # User's answers JSON
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="quiz_attempts")
    topic: Mapped[Optional["RoadmapTopic"]] = relationship(
        back_populates="quiz_attempts"
    )

    def __repr__(self) -> str:
        return (
            f"QuizAttempt(id={self.id!r}, topic={self.topic_name!r}, "
            f"score={self.score_percent}%)"
        )


# ─── Study Sessions ──────────────────────────────────────────────────────────


class StudySession(Base):
    """Daily study time log."""

    __tablename__ = "study_sessions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    duration_hours: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="study_sessions")

    def __repr__(self) -> str:
        return f"StudySession(id={self.id!r}, hours={self.duration_hours})"


# ─── Chat History ─────────────────────────────────────────────────────────────


class ChatHistory(Base):
    """Conversation history with agents."""

    __tablename__ = "chat_history"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    role: Mapped[str] = mapped_column(String(20))  # user, assistant
    content: Mapped[str] = mapped_column(Text)
    agent_used: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # supervisor, planner, researcher, tutor
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="chat_messages")

    def __repr__(self) -> str:
        return f"ChatHistory(id={self.id!r}, role={self.role!r})"


# ─── Adaptation Log ───────────────────────────────────────────────────────────


class AdaptationLog(Base):
    """
    Log of adaptive learning insights and triggers.

    Tracks all adaptation decisions made by the AdaptiveLearningEngine
    for analytics and continuous improvement.
    """

    __tablename__ = "adaptation_logs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    trigger_type: Mapped[str] = mapped_column(
        String(50)
    )  # quiz_poor_score, behind_schedule, etc.
    severity: Mapped[str] = mapped_column(
        String(20)
    )  # low, medium, high, critical
    diagnosis: Mapped[str] = mapped_column(Text)
    recommendation: Mapped[str] = mapped_column(Text)
    actionable_steps: Mapped[str] = mapped_column(Text)  # Newline-separated
    affected_topics: Mapped[str] = mapped_column(Text, nullable=True)  # Comma-separated
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    applied: Mapped[bool] = mapped_column(default=False)  # Whether recommendation was applied
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="adaptation_logs")

    def __repr__(self) -> str:
        return f"AdaptationLog(id={self.id!r}, trigger={self.trigger_type!r}, severity={self.severity!r})"
