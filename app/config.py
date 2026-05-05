"""
Configuration manager for Personal Learning Agent.

Singleton pattern — loads .env and prompts.yaml once, accessible everywhere.
"""

import os
import yaml
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


class ConfigManager:
    """
    Central configuration manager (Singleton).

    Handles:
    - Environment variables (API keys, model names)
    - Prompt templates from prompts.yaml
    - Learning styles, knowledge levels, subject categories
    """

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_all()
        return cls._instance

    def _load_all(self):
        """Load environment variables and YAML config."""
        self._load_config()

    def _load_config(self):
        """Load configuration from prompts.yaml."""
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "prompts.yaml"
        )
        with open(config_path, "r", encoding="utf-8") as file:
            self._config = yaml.safe_load(file)

    # ── Environment Variables ──────────────────────────────────

    @property
    def groq_api_key(self) -> str:
        return os.getenv("GROQ_API_KEY", "")

    @property
    def groq_model_name(self) -> str:
        return os.getenv(
            "GROQ_MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct"
        )

    @property
    def embedding_model(self) -> str:
        return os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    @property
    def chroma_persist_dir(self) -> str:
        return os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    @property
    def chroma_collection_name(self) -> str:
        return os.getenv("CHROMA_COLLECTION_NAME", "pla_study_materials")

    @property
    def api_host(self) -> str:
        return os.getenv("API_HOST", "0.0.0.0")

    @property
    def api_port(self) -> int:
        return int(os.getenv("API_PORT", "8000"))

    @property
    def database_url(self) -> str:
        return os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/pla_db",
        )

    # ── Persona Accessors ─────────────────────────────────────

    def get_persona(self, persona_type: str) -> Dict[str, Any]:
        """Get a specific agent persona configuration."""
        return self._config.get("personas", {}).get(persona_type, {})

    def get_persona_prompt(self, persona_type: str) -> str:
        """Get the system prompt for a specific agent persona."""
        return self.get_persona(persona_type).get("system_prompt", "")

    # ── Prompt Template Accessors ─────────────────────────────

    def get_prompt(self, prompt_type: str, prompt_name: str = "base") -> Optional[str]:
        """
        Get a specific prompt template.

        Args:
            prompt_type: e.g. 'roadmap_generation', 'quiz_generation'
            prompt_name: e.g. 'base' (default)
        """
        return (
            self._config.get("prompts", {}).get(prompt_type, {}).get(prompt_name)
        )

    def format_prompt(
        self, prompt_type: str, prompt_name: str = "base", **kwargs
    ) -> Optional[str]:
        """Get and format a prompt template with variables."""
        template = self.get_prompt(prompt_type, prompt_name)
        if template:
            return template.format(**kwargs)
        return None

    # ── Learning Style Accessors ──────────────────────────────

    def get_learning_style_info(self, learning_style: str) -> Dict[str, Any]:
        """Get learning style-specific information."""
        return self._config.get("learning_styles", {}).get(learning_style, {})

    def get_all_learning_styles(self) -> List[str]:
        """Get list of all available learning styles."""
        return list(self._config.get("learning_styles", {}).keys())

    # ── Knowledge Level Accessors ─────────────────────────────

    def get_knowledge_level_info(self, level: str) -> Dict[str, Any]:
        """Get knowledge level information."""
        return self._config.get("knowledge_levels", {}).get(level, {})

    def get_all_knowledge_levels(self) -> List[str]:
        """Get list of all available knowledge levels."""
        return list(self._config.get("knowledge_levels", {}).keys())

    # ── Subject Category Accessors ────────────────────────────

    def get_subject_category_info(self, category: str) -> Dict[str, Any]:
        """Get subject category information."""
        return self._config.get("subject_categories", {}).get(category, {})

    def get_all_subject_categories(self) -> List[str]:
        """Get list of all available subject categories."""
        return list(self._config.get("subject_categories", {}).keys())


# Global singleton instance
config = ConfigManager()
