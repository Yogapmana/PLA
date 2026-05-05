"""
CRUD operations for Personal Learning Agent database.

Provides functions for creating, reading, updating, and querying
all database models. Used by API endpoints and tools.
"""

import logging
from datetime import datetime
from typing import Optional, List

from sqlalchemy import func, desc
from sqlalchemy.orm import Session

from app.database.models import (
    User,
    Roadmap,
    RoadmapTopic,
    Schedule,
    ProgressEntry,
    QuizAttempt,
    StudySession,
    ChatHistory,
)

logger = logging.getLogger(__name__)


# ─── Users ────────────────────────────────────────────────────────────────────


def create_user(
    db: Session,
    name: str,
    email: Optional[str] = None,
    learning_style: Optional[str] = None,
    knowledge_level: Optional[str] = None,
    preferences: Optional[dict] = None,
) -> User:
    """Create a new user."""
    user = User(
        name=name,
        email=email,
        learning_style=learning_style,
        knowledge_level=knowledge_level,
        preferences=preferences,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"Created user: {user.id} ({name})")
    return user


def get_user(db: Session, user_id: str) -> Optional[User]:
    """Get a user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get a user by email."""
    return db.query(User).filter(User.email == email).first()


def update_user_preferences(
    db: Session,
    user_id: str,
    learning_style: Optional[str] = None,
    knowledge_level: Optional[str] = None,
    preferences: Optional[dict] = None,
) -> Optional[User]:
    """Update a user's learning preferences."""
    user = get_user(db, user_id)
    if not user:
        return None

    if learning_style is not None:
        user.learning_style = learning_style
    if knowledge_level is not None:
        user.knowledge_level = knowledge_level
    if preferences is not None:
        user.preferences = preferences

    db.commit()
    db.refresh(user)
    return user


# ─── Roadmaps ─────────────────────────────────────────────────────────────────


def save_roadmap(
    db: Session,
    user_id: str,
    goal: str,
    duration: str,
    level: str,
    hours_per_day: float,
    content: str,
) -> Roadmap:
    """Save a generated roadmap to the database."""
    roadmap = Roadmap(
        user_id=user_id,
        goal=goal,
        duration=duration,
        level=level,
        hours_per_day=hours_per_day,
        content=content,
        status="active",
    )
    db.add(roadmap)
    db.commit()
    db.refresh(roadmap)
    logger.info(f"Saved roadmap: {roadmap.id} for user {user_id}")
    return roadmap


def get_user_roadmaps(db: Session, user_id: str) -> List[Roadmap]:
    """Get all roadmaps for a user, newest first."""
    return (
        db.query(Roadmap)
        .filter(Roadmap.user_id == user_id)
        .order_by(desc(Roadmap.created_at))
        .all()
    )


def get_active_roadmap(db: Session, user_id: str) -> Optional[Roadmap]:
    """Get the user's active roadmap (most recent active one)."""
    return (
        db.query(Roadmap)
        .filter(Roadmap.user_id == user_id, Roadmap.status == "active")
        .order_by(desc(Roadmap.created_at))
        .first()
    )


def get_roadmap(db: Session, roadmap_id: str) -> Optional[Roadmap]:
    """Get a specific roadmap by ID."""
    return db.query(Roadmap).filter(Roadmap.id == roadmap_id).first()


# ─── Roadmap Topics ──────────────────────────────────────────────────────────


def add_roadmap_topic(
    db: Session,
    roadmap_id: str,
    week_number: int,
    topic_name: str,
    description: str = "",
    estimated_hours: float = 0.0,
    sort_order: int = 0,
) -> RoadmapTopic:
    """Add a topic to a roadmap."""
    topic = RoadmapTopic(
        roadmap_id=roadmap_id,
        week_number=week_number,
        topic_name=topic_name,
        description=description,
        estimated_hours=estimated_hours,
        sort_order=sort_order,
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


def get_roadmap_topics(db: Session, roadmap_id: str) -> List[RoadmapTopic]:
    """Get all topics for a roadmap, ordered by week and sort_order."""
    return (
        db.query(RoadmapTopic)
        .filter(RoadmapTopic.roadmap_id == roadmap_id)
        .order_by(RoadmapTopic.week_number, RoadmapTopic.sort_order)
        .all()
    )


def update_topic_status(
    db: Session, topic_id: str, status: str
) -> Optional[RoadmapTopic]:
    """Update a topic's status (pending, in_progress, completed, skipped)."""
    topic = db.query(RoadmapTopic).filter(RoadmapTopic.id == topic_id).first()
    if topic:
        topic.status = status
        db.commit()
        db.refresh(topic)
    return topic


# ─── Schedules ────────────────────────────────────────────────────────────────


def save_schedule(
    db: Session,
    roadmap_id: str,
    content: str,
    preferred_time: str = "pagi",
    hours_per_day: float = 2.0,
) -> Schedule:
    """Save a generated schedule."""
    schedule = Schedule(
        roadmap_id=roadmap_id,
        content=content,
        preferred_time=preferred_time,
        hours_per_day=hours_per_day,
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


# ─── Progress Entries ─────────────────────────────────────────────────────────


def save_progress(
    db: Session,
    user_id: str,
    topic_id: Optional[str] = None,
    status: str = "in_progress",
    notes: Optional[str] = None,
    time_spent_hours: float = 0.0,
) -> ProgressEntry:
    """Save a progress entry for a user."""
    entry = ProgressEntry(
        user_id=user_id,
        topic_id=topic_id,
        status=status,
        notes=notes,
        time_spent_hours=time_spent_hours,
        completed_at=datetime.utcnow() if status == "completed" else None,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_user_progress(db: Session, user_id: str) -> List[ProgressEntry]:
    """Get all progress entries for a user."""
    return (
        db.query(ProgressEntry)
        .filter(ProgressEntry.user_id == user_id)
        .order_by(desc(ProgressEntry.created_at))
        .all()
    )


def calculate_completion_percent(db: Session, roadmap_id: str) -> float:
    """Calculate completion percentage for a roadmap."""
    total = (
        db.query(func.count(RoadmapTopic.id))
        .filter(RoadmapTopic.roadmap_id == roadmap_id)
        .scalar()
    )
    if not total:
        return 0.0

    completed = (
        db.query(func.count(RoadmapTopic.id))
        .filter(
            RoadmapTopic.roadmap_id == roadmap_id,
            RoadmapTopic.status == "completed",
        )
        .scalar()
    )
    return round((completed / total) * 100, 1)


def get_streak_count(db: Session, user_id: str) -> int:
    """Calculate the current study streak (consecutive days with activity)."""
    sessions = (
        db.query(func.date(StudySession.started_at))
        .filter(StudySession.user_id == user_id)
        .distinct()
        .order_by(desc(func.date(StudySession.started_at)))
        .all()
    )
    if not sessions:
        return 0

    streak = 0
    today = datetime.utcnow().date()
    for (session_date,) in sessions:
        expected = today if streak == 0 else today.__class__.fromordinal(
            today.toordinal() - streak
        )
        if session_date == expected:
            streak += 1
        else:
            break
    return streak


# ─── Quiz Attempts ────────────────────────────────────────────────────────────


def save_quiz_attempt(
    db: Session,
    user_id: str,
    topic_name: str,
    level: str,
    total_questions: int,
    correct_answers: int = 0,
    score_percent: float = 0.0,
    quiz_content: Optional[str] = None,
    user_answers: Optional[str] = None,
    topic_id: Optional[str] = None,
) -> QuizAttempt:
    """Save a quiz attempt record."""
    attempt = QuizAttempt(
        user_id=user_id,
        topic_id=topic_id,
        topic_name=topic_name,
        level=level,
        total_questions=total_questions,
        correct_answers=correct_answers,
        score_percent=score_percent,
        quiz_content=quiz_content,
        user_answers=user_answers,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    logger.info(
        f"Quiz attempt saved: user={user_id}, topic={topic_name}, "
        f"score={score_percent}%"
    )
    return attempt


def get_quiz_history(
    db: Session, user_id: str, limit: int = 20
) -> List[QuizAttempt]:
    """Get quiz history for a user, newest first."""
    return (
        db.query(QuizAttempt)
        .filter(QuizAttempt.user_id == user_id)
        .order_by(desc(QuizAttempt.created_at))
        .limit(limit)
        .all()
    )


def get_weak_areas(db: Session, user_id: str) -> List[str]:
    """
    Identify weak areas based on quiz scores.

    Returns topic names where average score < 60%.
    Used by the quiz generator and adaptive planner.
    """
    results = (
        db.query(
            QuizAttempt.topic_name,
            func.avg(QuizAttempt.score_percent).label("avg_score"),
        )
        .filter(QuizAttempt.user_id == user_id)
        .group_by(QuizAttempt.topic_name)
        .having(func.avg(QuizAttempt.score_percent) < 60.0)
        .all()
    )
    return [topic_name for topic_name, _ in results]


# ─── Study Sessions ──────────────────────────────────────────────────────────


def log_study_session(
    db: Session,
    user_id: str,
    duration_hours: float,
    notes: Optional[str] = None,
) -> StudySession:
    """Log a study session."""
    session = StudySession(
        user_id=user_id,
        duration_hours=duration_hours,
        notes=notes,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_total_study_hours(db: Session, user_id: str) -> float:
    """Get total study hours for a user."""
    result = (
        db.query(func.sum(StudySession.duration_hours))
        .filter(StudySession.user_id == user_id)
        .scalar()
    )
    return result or 0.0


# ─── Chat History ─────────────────────────────────────────────────────────────


def save_chat_message(
    db: Session,
    user_id: str,
    role: str,
    content: str,
    agent_used: Optional[str] = None,
) -> ChatHistory:
    """Save a chat message to history."""
    message = ChatHistory(
        user_id=user_id,
        role=role,
        content=content,
        agent_used=agent_used,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_chat_history(
    db: Session, user_id: str, limit: int = 50
) -> List[ChatHistory]:
    """Get chat history for a user, newest first."""
    return (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == user_id)
        .order_by(desc(ChatHistory.created_at))
        .limit(limit)
        .all()
    )
