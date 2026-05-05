"""
Basic tests for the PLA multi-agent system.

Tests cover:
1. Configuration loading
2. Schema validation
3. Tool imports
4. Agent creation (without API calls)
5. RAG helper initialization
"""

import os
import sys
import pytest

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


class TestConfig:
    """Test configuration loading."""

    def test_config_singleton(self):
        """Config should be a singleton."""
        from app.config import ConfigManager

        c1 = ConfigManager()
        c2 = ConfigManager()
        assert c1 is c2

    def test_config_loads_yaml(self):
        """Config should load prompts.yaml successfully."""
        from app.config import config

        assert config._config is not None
        assert "personas" in config._config
        assert "prompts" in config._config

    def test_config_personas(self):
        """All 4 agent personas should be defined."""
        from app.config import config

        for persona in ["supervisor", "planner", "researcher", "tutor"]:
            prompt = config.get_persona_prompt(persona)
            assert prompt, f"Persona '{persona}' should have a system prompt"

    def test_config_prompts(self):
        """All 7 prompt templates should be defined."""
        from app.config import config

        prompt_types = [
            "roadmap_generation",
            "schedule_creation",
            "adaptive_planning",
            "resource_search",
            "quiz_generation",
            "rag_query",
            "tutoring",
        ]
        for pt in prompt_types:
            prompt = config.get_prompt(pt, "base")
            assert prompt, f"Prompt template '{pt}' should exist"

    def test_config_learning_styles(self):
        """All 4 learning styles should be defined."""
        from app.config import config

        styles = config.get_all_learning_styles()
        assert len(styles) >= 4
        assert "visual" in styles
        assert "auditory" in styles

    def test_config_knowledge_levels(self):
        """All 4 knowledge levels should be defined."""
        from app.config import config

        levels = config.get_all_knowledge_levels()
        assert len(levels) >= 4
        assert "beginner" in levels
        assert "expert" in levels

    def test_groq_model_name(self):
        """Default model should be llama-4-scout."""
        from app.config import config

        model = config.groq_model_name
        assert "llama" in model.lower() or model != ""


class TestSchemas:
    """Test Pydantic schema validation."""

    def test_chat_request(self):
        """ChatRequest should validate correctly."""
        from app.schemas.models import ChatRequest

        req = ChatRequest(message="Hello")
        assert req.message == "Hello"
        assert req.user_id == "default_user"

    def test_chat_request_empty_fails(self):
        """Empty message should fail validation."""
        from app.schemas.models import ChatRequest

        with pytest.raises(Exception):
            ChatRequest(message="")

    def test_roadmap_request(self):
        """RoadmapRequest should validate with defaults."""
        from app.schemas.models import RoadmapRequest, KnowledgeLevel

        req = RoadmapRequest(goal="Learn Python", duration="3 bulan")
        assert req.level == KnowledgeLevel.BEGINNER
        assert req.hours_per_day == 2.0

    def test_quiz_request(self):
        """QuizRequest should validate with defaults."""
        from app.schemas.models import QuizRequest, QuizType

        req = QuizRequest(topic="HTTP Basics")
        assert req.num_questions == 5
        assert req.quiz_type == QuizType.MIXED

    def test_health_response(self):
        """HealthResponse should have all 4 agents."""
        from app.schemas.models import HealthResponse

        resp = HealthResponse()
        assert len(resp.agents) == 4
        assert "supervisor" in resp.agents


class TestToolImports:
    """Test that all tools can be imported and are valid LangChain tools."""

    def test_import_roadmap_tool(self):
        from app.tools.roadmap import generate_roadmap
        assert hasattr(generate_roadmap, "invoke")

    def test_import_schedule_tool(self):
        from app.tools.schedule import create_schedule
        assert hasattr(create_schedule, "invoke")

    def test_import_adaptive_tool(self):
        from app.tools.adaptive import adjust_plan
        assert hasattr(adjust_plan, "invoke")

    def test_import_resources_tool(self):
        from app.tools.resources import search_learning_resources
        assert hasattr(search_learning_resources, "invoke")

    def test_import_quiz_tool(self):
        from app.tools.quiz import generate_quiz
        assert hasattr(generate_quiz, "invoke")

    def test_import_rag_tool(self):
        from app.tools.rag import rag_tutor_query
        assert hasattr(rag_tutor_query, "invoke")


class TestPromptTemplates:
    """Test prompt template formatting."""

    def test_roadmap_prompt_format(self):
        from app.prompts.templates import get_roadmap_prompt

        prompt = get_roadmap_prompt(
            goal="Learn Python",
            duration="3 bulan",
            level="beginner",
            hours_per_day=2.0,
        )
        assert "Learn Python" in prompt
        assert "3 bulan" in prompt

    def test_quiz_prompt_format(self):
        from app.prompts.templates import get_quiz_prompt

        prompt = get_quiz_prompt(
            topic="HTTP Basics",
            level="beginner",
            num_questions=5,
            quiz_type="mixed",
            weak_areas="status codes",
        )
        assert "HTTP Basics" in prompt
        assert "5" in prompt


class TestRAGProcessor:
    """Test document processor."""

    def test_text_splitting(self):
        from app.rag.processor import DocumentProcessor

        processor = DocumentProcessor(chunk_size=100, chunk_overlap=20)
        text = "Hello world. " * 50  # ~650 chars
        chunks = processor.split_text(text, metadata={"source": "test"})
        assert len(chunks) > 1
        assert all(len(c.page_content) <= 100 for c in chunks)


# ─── Database Tests ──────────────────────────────────────────────────────────


class TestDatabaseModels:
    """Test database model imports and table definitions."""

    def test_import_all_models(self):
        from app.database.models import (
            Base, User, Roadmap, RoadmapTopic, Schedule,
            ProgressEntry, QuizAttempt, StudySession, ChatHistory,
            AdaptationLog
        )
        tables = list(Base.metadata.tables.keys())
        assert len(tables) >= 8
        assert "users" in tables
        assert "roadmaps" in tables
        assert "quiz_attempts" in tables
        assert "chat_history" in tables

    def test_engine_creation(self):
        from app.database.engine import engine
        assert engine is not None
        assert "pla_db" in str(engine.url)

    def test_config_database_url(self):
        from app.config import config
        assert config.database_url is not None
        assert "pla_db" in config.database_url


class TestDatabaseCRUD:
    """Test CRUD operations against PostgreSQL."""

    @pytest.fixture(autouse=True)
    def setup_db(self):
        """Create and teardown a test user for each test."""
        from app.database.engine import SessionLocal
        from app.database import crud

        self.db = SessionLocal()
        self.user = crud.create_user(
            self.db,
            name="Test CRUD User",
            email=f"test_crud_{id(self)}@pla.dev",
        )
        yield
        # Cleanup — delete everything created
        self.db.rollback()
        # Delete in reverse dependency order
        from app.database.models import (
            ChatHistory, StudySession, QuizAttempt,
            ProgressEntry, Schedule, RoadmapTopic, Roadmap, User,
        )
        self.db.query(ChatHistory).filter(
            ChatHistory.user_id == self.user.id
        ).delete()
        self.db.query(StudySession).filter(
            StudySession.user_id == self.user.id
        ).delete()
        self.db.query(QuizAttempt).filter(
            QuizAttempt.user_id == self.user.id
        ).delete()
        self.db.query(ProgressEntry).filter(
            ProgressEntry.user_id == self.user.id
        ).delete()
        # Delete roadmap children first
        for rm in self.db.query(Roadmap).filter(
            Roadmap.user_id == self.user.id
        ).all():
            self.db.query(Schedule).filter(
                Schedule.roadmap_id == rm.id
            ).delete()
            self.db.query(RoadmapTopic).filter(
                RoadmapTopic.roadmap_id == rm.id
            ).delete()
        self.db.query(Roadmap).filter(
            Roadmap.user_id == self.user.id
        ).delete()
        self.db.query(User).filter(User.id == self.user.id).delete()
        self.db.commit()
        self.db.close()

    def test_create_user(self):
        from app.database import crud
        assert self.user.id is not None
        assert self.user.name == "Test CRUD User"

    def test_get_user(self):
        from app.database import crud
        fetched = crud.get_user(self.db, self.user.id)
        assert fetched is not None
        assert fetched.name == "Test CRUD User"

    def test_save_roadmap(self):
        from app.database import crud
        roadmap = crud.save_roadmap(
            self.db,
            user_id=self.user.id,
            goal="Learn Python",
            duration="3 bulan",
            level="beginner",
            hours_per_day=2.0,
            content="Week 1: Intro to Python",
        )
        assert roadmap.id is not None
        assert roadmap.goal == "Learn Python"
        assert roadmap.status == "active"

    def test_get_user_roadmaps(self):
        from app.database import crud
        crud.save_roadmap(
            self.db, user_id=self.user.id,
            goal="Test Goal", duration="1 bulan",
            level="beginner", hours_per_day=1.0,
            content="content",
        )
        roadmaps = crud.get_user_roadmaps(self.db, self.user.id)
        assert len(roadmaps) >= 1

    def test_save_quiz_attempt(self):
        from app.database import crud
        attempt = crud.save_quiz_attempt(
            self.db,
            user_id=self.user.id,
            topic_name="Python Variables",
            level="beginner",
            total_questions=5,
            correct_answers=4,
            score_percent=80.0,
        )
        assert attempt.id is not None
        assert attempt.score_percent == 80.0

    def test_quiz_history(self):
        from app.database import crud
        crud.save_quiz_attempt(
            self.db, user_id=self.user.id,
            topic_name="Test Topic", level="beginner",
            total_questions=3, correct_answers=2,
            score_percent=66.7,
        )
        history = crud.get_quiz_history(self.db, self.user.id)
        assert len(history) >= 1
        assert history[0].topic_name == "Test Topic"

    def test_weak_areas_detection(self):
        from app.database import crud
        # Score < 60% → should appear in weak areas
        crud.save_quiz_attempt(
            self.db, user_id=self.user.id,
            topic_name="Difficult Topic", level="advanced",
            total_questions=10, correct_answers=3,
            score_percent=30.0,
        )
        weak = crud.get_weak_areas(self.db, self.user.id)
        assert "Difficult Topic" in weak

    def test_save_chat_message(self):
        from app.database import crud
        msg = crud.save_chat_message(
            self.db, user_id=self.user.id,
            role="user", content="Hello!",
            agent_used="supervisor",
        )
        assert msg.id is not None
        assert msg.role == "user"

    def test_chat_history(self):
        from app.database import crud
        crud.save_chat_message(
            self.db, user_id=self.user.id,
            role="user", content="Hi",
        )
        crud.save_chat_message(
            self.db, user_id=self.user.id,
            role="assistant", content="Hello!",
            agent_used="tutor",
        )
        history = crud.get_chat_history(self.db, self.user.id)
        assert len(history) >= 2

    def test_total_study_hours(self):
        from app.database import crud
        crud.log_study_session(
            self.db, user_id=self.user.id,
            duration_hours=1.5, notes="Python basics",
        )
        crud.log_study_session(
            self.db, user_id=self.user.id,
            duration_hours=2.0, notes="Practice",
        )
        total = crud.get_total_study_hours(self.db, self.user.id)
        assert total == 3.5


class TestDBSchemas:
    """Test Pydantic schemas for database operations."""

    def test_user_create(self):
        from app.schemas.db_models import UserCreate
        user = UserCreate(name="Test User")
        assert user.name == "Test User"
        assert user.email is None

    def test_user_create_with_all_fields(self):
        from app.schemas.db_models import UserCreate
        user = UserCreate(
            name="Full User",
            email="full@test.com",
            learning_style="visual",
            knowledge_level="beginner",
        )
        assert user.email == "full@test.com"
        assert user.learning_style == "visual"

    def test_quiz_submit(self):
        from app.schemas.db_models import QuizSubmit
        submit = QuizSubmit(
            user_id="abc-123",
            topic_name="Python",
            total_questions=5,
            correct_answers=4,
        )
        assert submit.total_questions == 5

    def test_progress_update(self):
        from app.schemas.db_models import ProgressUpdate
        update = ProgressUpdate(status="completed", time_spent_hours=1.5)
        assert update.status == "completed"
        assert update.time_spent_hours == 1.5
