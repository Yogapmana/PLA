"""
FastAPI server for Personal Learning Agent.

Main entrypoint — provides REST API endpoints for the multi-agent system
with PostgreSQL database persistence.

Endpoints:
    POST /api/chat           — Main chat (routed by Supervisor)
    POST /api/roadmap        — Generate learning roadmap
    POST /api/quiz           — Generate interactive quiz
    POST /api/resources      — Search learning resources
    POST /api/rag/upload     — Upload document to RAG knowledge base
    POST /api/rag/query      — Query RAG tutor
    GET  /api/health         — Health check
    POST /api/users          — Create user
    GET  /api/users/{id}     — Get user profile
    PUT  /api/users/{id}     — Update user preferences
    GET  /api/users/{id}/progress   — Progress summary
    GET  /api/users/{id}/roadmaps   — User's roadmaps
    GET  /api/users/{id}/quiz-history — Quiz history
    POST /api/users/{id}/progress   — Update progress
    POST /api/quiz/submit    — Submit quiz answers
    POST /api/users/{id}/study-sessions — Log study session
"""

import os
import logging
import tempfile
from enum import Enum
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import config
from app.database.engine import get_db, init_db
from app.database import crud
from app.schemas.models import (
    ChatRequest,
    ChatResponse,
    RoadmapRequest,
    RoadmapResponse,
    ScheduleRequest,
    ScheduleResponse,
    QuizRequest,
    QuizResponse,
    ResourceRequest,
    ResourceResponse,
    RAGUploadResponse,
    RAGQueryRequest,
    RAGQueryResponse,
    HealthResponse,
)
from app.schemas.db_models import (
    UserCreate,
    UserUpdate,
    UserResponse,
    RoadmapDBResponse,
    ProgressUpdate,
    ProgressSummary,
    QuizSubmit,
    QuizAttemptResponse,
    StudySessionCreate,
    StudySessionResponse,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("pla")


# ─── Lifespan ────────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("=" * 60)
    logger.info("Personal Learning Agent v2.0 — Starting up...")
    logger.info(f"Model: {config.groq_model_name}")
    logger.info(f"Embeddings: {config.embedding_model}")
    logger.info(f"Database: {config.database_url.split('@')[-1] if '@' in config.database_url else 'configured'}")
    logger.info("=" * 60)

    # Initialize database tables
    init_db()
    logger.info("Database tables initialized ✓")

    yield

    logger.info("PLA shutting down...")


# ─── FastAPI App ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="Personal Learning Agent",
    description=(
        "AI-powered adaptive learning mentor with multi-agent system. "
        "Uses Supervisor → Planner, Researcher, Tutor architecture "
        "with PostgreSQL persistence."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware for React Native / web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ═══════════════════════════════════════════════════════════════════════════════
#  HEALTH CHECK
# ═══════════════════════════════════════════════════════════════════════════════


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version="2.0.0",
        model=config.groq_model_name,
        agents=["supervisor", "planner", "researcher", "tutor"],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  USERS
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/users", response_model=UserResponse, status_code=201)
async def create_user(request: UserCreate, db: Session = Depends(get_db)):
    """Create a new user profile."""
    # Check if email already exists
    if request.email:
        existing = crud.get_user_by_email(db, request.email)
        if existing:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )

    user = crud.create_user(
        db=db,
        name=request.name,
        email=request.email,
        learning_style=request.learning_style,
        knowledge_level=request.knowledge_level,
        preferences=request.preferences,
    )
    return user


@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, db: Session = Depends(get_db)):
    """Get a user profile by ID."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/api/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str, request: UserUpdate, db: Session = Depends(get_db)
):
    """Update user learning preferences."""
    user = crud.update_user_preferences(
        db=db,
        user_id=user_id,
        learning_style=request.learning_style,
        knowledge_level=request.knowledge_level,
        preferences=request.preferences,
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ═══════════════════════════════════════════════════════════════════════════════
#  CHAT (Supervisor)
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Main chat endpoint — routes the message through the Supervisor agent.
    Saves conversation to chat_history.
    """
    try:
        from app.agents.supervisor import invoke_supervisor

        # Get chat history (limit to last 6 messages for context window)
        history_records = crud.get_chat_history(db, request.user_id or "default_user", limit=6)
        # Reverse to get chronological order
        chat_history = []
        for record in reversed(history_records):
            chat_history.append({"role": record.role, "content": record.content})

        # Save user message
        crud.save_chat_message(
            db=db,
            user_id=request.user_id or "default_user",
            role="user",
            content=request.message,
        )

        result = invoke_supervisor(
            message=request.message,
            user_id=request.user_id,
            chat_history=chat_history
        )

        # Save agent response
        crud.save_chat_message(
            db=db,
            user_id=request.user_id or "default_user",
            role="assistant",
            content=result["response"],
            agent_used=result["agent_used"],
        )

        return ChatResponse(
            response=result["response"],
            agent_used=result["agent_used"],
        )
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}",
        )


# ═══════════════════════════════════════════════════════════════════════════════
#  ROADMAP (Direct Tool Call + DB Persistence)
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/roadmap", response_model=RoadmapResponse)
async def api_generate_roadmap(
    request: RoadmapRequest, db: Session = Depends(get_db)
):
    """
    Generate a personalized learning roadmap and save to database.

    Also parses the roadmap text into structured topics for granular tracking.
    """
    try:
        from app.tools.roadmap import generate_roadmap
        from app.tools.roadmap_parser import parse_roadmap

        logger.info(f"Generating roadmap: goal={request.goal}")

        result = generate_roadmap.invoke({
            "goal": request.goal,
            "duration": request.duration,
            "level": request.level.value,
            "hours_per_day": request.hours_per_day,
        })

        # Auto-save to database (use default_user if no user_id)
        user_id = "default_user"
        user = crud.get_user(db, user_id)
        if not user:
            user = crud.create_user(db, name="Default User")
            user_id = user.id

        roadmap_db = crud.save_roadmap(
            db=db,
            user_id=user_id,
            goal=request.goal,
            duration=request.duration,
            level=request.level.value,
            hours_per_day=request.hours_per_day,
            content=result,
        )

        # Parse roadmap text into structured topics
        parse_result = parse_roadmap(result)
        if parse_result.topics:
            logger.info(f"Parsed {len(parse_result.topics)} topics from roadmap")
            for topic in parse_result.topics:
                crud.add_roadmap_topic(
                    db=db,
                    roadmap_id=roadmap_db.id,
                    week_number=topic.week_number,
                    topic_name=topic.topic_name,
                    description=topic.description[:500] if topic.description else "",
                    estimated_hours=topic.estimated_hours,
                    sort_order=topic.sort_order,
                )

        return RoadmapResponse(
            roadmap=result,
            goal=request.goal,
            duration=request.duration,
            level=request.level.value,
        )
    except Exception as e:
        logger.error(f"Roadmap error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
#  SCHEDULE (Direct Tool Call)
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/schedule", response_model=ScheduleResponse)
async def api_create_schedule(
    request: ScheduleRequest, db: Session = Depends(get_db)
):
    """
    Create a study schedule from a roadmap.

    Can use either:
    - roadmap_id: Load roadmap from database and convert to schedule
    - roadmap: Use provided roadmap text directly

    Saves generated schedule to database.
    """
    try:
        from app.tools.schedule import create_schedule

        roadmap_content = request.roadmap

        # If roadmap_id provided, load from database
        if request.roadmap_id:
            roadmap_db = crud.get_roadmap(db, request.roadmap_id)
            if not roadmap_db:
                raise HTTPException(
                    status_code=404,
                    detail=f"Roadmap with id '{request.roadmap_id}' not found",
                )
            roadmap_content = roadmap_db.content

        # Fallback: require either roadmap_id or roadmap content
        if not roadmap_content:
            raise HTTPException(
                status_code=400,
                detail="Either 'roadmap_id' or 'roadmap' content must be provided",
            )

        logger.info(f"Creating schedule for roadmap: {request.roadmap_id or 'text provided'}")

        result = create_schedule.invoke({
            "roadmap": roadmap_content,
            "hours_per_day": request.hours_per_day,
            "preferred_time": request.preferred_time,
        })

        # Save schedule to database if we have a roadmap_id
        if request.roadmap_id:
            crud.save_schedule(
                db=db,
                roadmap_id=request.roadmap_id,
                content=result,
                preferred_time=request.preferred_time,
                hours_per_day=request.hours_per_day,
            )
            logger.info(f"Schedule saved for roadmap {request.roadmap_id}")

        return ScheduleResponse(
            schedule=result,
            roadmap_id=request.roadmap_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Schedule creation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
#  QUIZ (Direct Tool Call)
# ═══════════════════════════════════════════════════════════════════════════════


class QuizFormat(str, Enum):
    JSON = "json"
    MARKDOWN = "markdown"


@app.post("/api/quiz", response_model=QuizResponse)
async def api_generate_quiz(request: QuizRequest, db: Session = Depends(get_db)):
    """Generate an interactive quiz for a topic.

    Supports both JSON (structured) and markdown formats.
    JSON format recommended for interactive UI with auto-scoring.
    """
    try:
        from app.tools.quiz_generator import generate_quiz_json, generate_quiz_markdown

        weak_areas_text = ", ".join(request.weak_areas) if request.weak_areas else "none"

        logger.info(f"Generating quiz: topic={request.topic}, format=json")

        previous_questions = []
        if request.user_id:
            # Fetch past history to avoid repeating questions
            history = crud.get_quiz_history(db, request.user_id)
            for attempt in history:
                if attempt.topic_name.lower() == request.topic.lower():
                    # Parse the quiz_content JSON to extract previous questions
                    import json
                    try:
                        content_dict = json.loads(attempt.quiz_content)
                        for q in content_dict.get("questions", []):
                            previous_questions.append(q.get("question", ""))
                    except Exception as e:
                        logger.warning(f"Failed to parse past quiz content for user {request.user_id}: {e}")

        # Generate structured JSON quiz (primary)
        result = generate_quiz_json.invoke({
            "topic": request.topic,
            "level": request.level.value,
            "num_questions": request.num_questions,
            "quiz_type": request.quiz_type.value,
            "weak_areas": weak_areas_text,
            "previous_questions": previous_questions[:20]  # Limit to 20 past questions to avoid huge context
        })

        return QuizResponse(
            quiz=result,
            topic=request.topic,
            num_questions=request.num_questions,
        )
    except Exception as e:
        logger.error(f"Quiz error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/quiz/submit", response_model=QuizAttemptResponse, status_code=201)
async def submit_quiz(request: QuizSubmit, db: Session = Depends(get_db)):
    """
    Submit quiz answers and save the attempt to database.

    Calculates score percentage and triggers adaptive planning insights.
    Auto-triggers adaptation if score is below 60%.
    """
    try:
        score = round(
            (request.correct_answers / request.total_questions) * 100, 1
        ) if request.total_questions > 0 else 0.0

        attempt = crud.save_quiz_attempt(
            db=db,
            user_id=request.user_id,
            topic_name=request.topic_name,
            level=request.level,
            total_questions=request.total_questions,
            correct_answers=request.correct_answers,
            score_percent=score,
            quiz_content=request.quiz_content,
            user_answers=request.user_answers,
            topic_id=request.topic_id,
        )

        # Auto-trigger adaptive planning based on score
        try:
            from app.tools.adaptive_engine import auto_adapt
            # Call auto_adapt for any score, it handles logic for good (>=80) and bad (<60) scores
            insights = auto_adapt(request.user_id, quiz_score=score, topic_name=request.topic_name)
            if insights:
                logger.info(f"Adaptive triggers for user {request.user_id}: {[i['trigger'] for i in insights]}")
            
            # If score is very good (>=80%) and topic_id is provided, auto-complete the topic
            if score >= 80.0 and request.topic_id:
                # Update progress to completed for this topic
                crud.update_topic_status(db, request.topic_id, "completed")
                logger.info(f"Auto-completed topic {request.topic_id} due to high quiz score ({score}%)")
                
        except Exception as adapt_err:
            logger.warning(f"Adaptive planning error: {adapt_err}")

        return attempt
    except Exception as e:
        logger.error(f"Quiz submit error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
#  RESOURCES (Direct Tool Call)
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/resources", response_model=ResourceResponse)
async def api_search_resources(request: ResourceRequest):
    """Search and curate learning resources for a topic."""
    try:
        from app.tools.resources import search_learning_resources

        logger.info(f"Searching resources: topic={request.topic}")

        result = search_learning_resources.invoke({
            "topic": request.topic,
            "level": request.level.value,
            "format_preference": request.format_preference.value,
        })

        return ResourceResponse(resources=result, topic=request.topic)
    except Exception as e:
        logger.error(f"Resource search error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
#  RAG UPLOAD & QUERY
# ═══════════════════════════════════════════════════════════════════════════════


@app.post("/api/rag/upload", response_model=RAGUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document (PDF or text) to the RAG knowledge base."""
    try:
        from app.tools.rag import get_rag_helper

        rag = get_rag_helper()

        allowed_types = {
            "application/pdf": "pdf",
            "text/plain": "text",
            "text/markdown": "text",
        }

        file_type = allowed_types.get(file.content_type)
        if not file_type:
            if file.filename and file.filename.endswith(".pdf"):
                file_type = "pdf"
            elif file.filename and file.filename.endswith((".txt", ".md")):
                file_type = "text"
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file.content_type}. "
                    f"Supported: PDF, TXT, MD",
                )

        suffix = ".pdf" if file_type == "pdf" else ".txt"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        try:
            if file_type == "pdf":
                success = rag.load_pdf(tmp_path)
            else:
                success = rag.load_text(tmp_path)
        finally:
            os.unlink(tmp_path)

        doc_count = rag.get_document_count()

        return RAGUploadResponse(
            success=success,
            message=(
                f"Document '{file.filename}' berhasil diupload dan diproses."
                if success
                else f"Gagal memproses document '{file.filename}'."
            ),
            document_count=doc_count,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RAG upload error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rag/query", response_model=RAGQueryResponse)
async def api_query_rag(request: RAGQueryRequest):
    """Query the RAG tutor — ask questions about uploaded study materials."""
    try:
        from app.tools.rag import rag_tutor_query

        result = rag_tutor_query.invoke({
            "question": request.question,
            "current_topic": request.current_topic or "general",
            "user_id": request.user_id or "default_user",
        })

        return RAGQueryResponse(answer=result, sources_used=True)
    except Exception as e:
        logger.error(f"RAG query error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
#  PROGRESS & ROADMAP HISTORY
# ═══════════════════════════════════════════════════════════════════════════════


@app.get("/api/users/{user_id}/roadmaps", response_model=list[RoadmapDBResponse])
async def get_user_roadmaps(user_id: str, db: Session = Depends(get_db)):
    """Get all roadmaps for a user."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.get_user_roadmaps(db, user_id)


@app.get("/api/users/{user_id}/progress", response_model=ProgressSummary)
async def get_progress_summary(user_id: str, db: Session = Depends(get_db)):
    """Get a comprehensive progress summary for a user."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get active roadmap for completion stats
    active_roadmap = crud.get_active_roadmap(db, user_id)
    completion = 0.0
    total_topics = 0
    completed_topics = 0

    if active_roadmap:
        completion = crud.calculate_completion_percent(db, active_roadmap.id)
        topics = crud.get_roadmap_topics(db, active_roadmap.id)
        total_topics = len(topics)
        completed_topics = sum(1 for t in topics if t.status == "completed")

    return ProgressSummary(
        user_id=user_id,
        total_topics=total_topics,
        completed_topics=completed_topics,
        completion_percent=completion,
        total_study_hours=crud.get_total_study_hours(db, user_id),
        streak_days=crud.get_streak_count(db, user_id),
        weak_areas=crud.get_weak_areas(db, user_id),
    )


@app.post("/api/users/{user_id}/progress", status_code=201)
async def update_progress(
    user_id: str, request: ProgressUpdate, db: Session = Depends(get_db)
):
    """Update progress for a specific topic."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    entry = crud.save_progress(
        db=db,
        user_id=user_id,
        topic_id=request.topic_id,
        status=request.status,
        notes=request.notes,
        time_spent_hours=request.time_spent_hours,
    )

    # If completing a topic, update the topic status too
    if request.topic_id and request.status == "completed":
        crud.update_topic_status(db, request.topic_id, "completed")

    return {"success": True, "entry_id": entry.id}


@app.get(
    "/api/users/{user_id}/quiz-history",
    response_model=list[QuizAttemptResponse],
)
async def get_quiz_history(user_id: str, db: Session = Depends(get_db)):
    """Get quiz attempt history for a user."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.get_quiz_history(db, user_id)


@app.post(
    "/api/users/{user_id}/study-sessions",
    response_model=StudySessionResponse,
    status_code=201,
)
async def log_study_session(
    user_id: str,
    request: StudySessionCreate,
    db: Session = Depends(get_db),
):
    """Log a study session for a user."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    session = crud.log_study_session(
        db=db,
        user_id=user_id,
        duration_hours=request.duration_hours,
        notes=request.notes,
    )
    return session


# ─── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=config.api_host,
        port=config.api_port,
        reload=True,
        log_level="info",
    )
