"""
Structured Quiz Generator.

Generates quizzes in JSON format with structured questions, answers,
and explanations that can be easily parsed for interactive UI.

Output format:
{
    "topic": "HTTP Basics",
    "level": "beginner",
    "questions": [
        {
            "id": 1,
            "type": "mcq",
            "question": "...",
            "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
            "correct_answer": 1,
            "explanation": "...",
            "key_concept": "...",
            "difficulty": "easy"
        },
        ...
    ]
}

Question types:
- mcq: Multiple choice with 4 options
- true_false: True/False statement
- fill_blank: Fill in the blank (code or text)
- code_challenge: Code with bug to fix
"""

import json
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


class QuestionType(str, Enum):
    """Types of quiz questions."""
    MCQ = "mcq"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    CODE_CHALLENGE = "code_challenge"


class Difficulty(str, Enum):
    """Question difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class QuizQuestion:
    """Structured quiz question."""
    id: int
    type: str
    question: str
    options: Optional[List[str]] = None
    correct_answer: Optional[Any] = None
    explanation: str = ""
    key_concept: str = ""
    difficulty: str = "medium"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "type": self.type,
            "question": self.question,
            "options": self.options,
            "correct_answer": self.correct_answer,
            "explanation": self.explanation,
            "key_concept": self.key_concept,
            "difficulty": self.difficulty,
        }


@dataclass
class QuizResult:
    """Complete quiz result."""
    topic: str
    level: str
    questions: List[QuizQuestion]
    metadata: Dict[str, Any]

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "topic": self.topic,
            "level": self.level,
            "questions": [q.to_dict() for q in self.questions],
            "metadata": self.metadata,
            "total_questions": len(self.questions),
            "types": list(set(q.type for q in self.questions)),
        }

    def to_markdown(self) -> str:
        """Convert to markdown format for display."""
        lines = [f"# Quiz: {self.topic} — Level: {self.level}\n"]

        for q in self.questions:
            lines.append(f"**Q{q.id} [{q.type.upper()}]**")
            lines.append(f"{q.question}\n")

            if q.options:
                for i, opt in enumerate(q.options):
                    marker = "✅" if i == q.correct_answer else "  "
                    lines.append(f"{marker} {opt}")

            lines.append(f"\n📖 Explanation: {q.explanation}")
            lines.append(f"🔑 Key Concept: {q.key_concept}")
            lines.append("---\n")

        return "\n".join(lines)


class QuizParser:
    """
    Parser to convert LLM text output into structured QuizResult.

    Handles various LLM output formats and extracts structured data.
    """

    # Patterns for parsing MCQ
    MCQ_PATTERNS = [
        # Pattern: "1. Question\nA) Option\nB) Option\n..."
        r"(?:Q?\d+[\.\)]\s*)(.+?)(?=\n[A-D][\)\.]|\n[A-D][\)\.])",
        # Pattern: "**Q1** [MCQ] Question"
        r"\*\*Q?(\d+)\*\*\s*(?:\[(\w+)\])?\s*(.+?)(?=\n[A-D][\)\.]|\n[A-D][\)\.])",
    ]

    OPTION_PATTERNS = [
        r"([A-D])[\)\.]\s*(.+)",
        r"(- )\s*([A-D])\.?\s*(.+)",
    ]

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def parse_from_text(self, text: str, topic: str, level: str) -> QuizResult:
        """
        Parse quiz text output into structured QuizResult.

        Args:
            text: Raw text output from LLM
            topic: Quiz topic
            level: Difficulty level

        Returns:
            QuizResult with structured questions
        """
        questions = []
        question_blocks = self._split_into_questions(text)

        for idx, block in enumerate(question_blocks, 1):
            question = self._parse_question_block(block, idx)
            if question:
                questions.append(question)

        return QuizResult(
            topic=topic,
            level=level,
            questions=questions,
            metadata={
                "source": "llm_generated",
                "raw_length": len(text),
            }
        )

    def _split_into_questions(self, text: str) -> List[str]:
        """Split text into individual question blocks."""
        # Common delimiters
        import re

        # Try to split by numbered questions
        patterns = [
            r"(?=Q\d+[\.\)]|^\d+[\.\)]\s)",
            r"(?=###\s+Q)",
            r"(?=\n\d+[\.\)])",
        ]

        for pattern in patterns:
            matches = re.split(pattern, text, flags=re.MULTILINE)
            if len(matches) > 1:
                return [m.strip() for m in matches if m.strip()]

        # Fallback: try to find question starts
        lines = text.split("\n")
        blocks = []
        current_block = []

        for line in lines:
            if re.match(r"^(Q?\d+[\.\)]\s|\d+\s+\w+\s+\w+|###\s+Q)", line.strip()):
                if current_block:
                    blocks.append("\n".join(current_block))
                current_block = [line]
            else:
                current_block.append(line)

        if current_block:
            blocks.append("\n".join(current_block))

        return blocks if blocks else [text]

    def _parse_question_block(self, block: str, question_id: int) -> Optional[QuizQuestion]:
        """Parse a single question block."""
        import re

        # Detect question type
        q_type = self._detect_question_type(block)

        # Extract question text
        question_text = self._extract_question_text(block)

        # Extract options (for MCQ)
        options = self._extract_options(block)

        # Extract answer
        correct_answer = self._extract_answer(block, q_type, options)

        # Extract explanation
        explanation = self._extract_field(block, ["explanation", "penjelasan", "explain"])

        # Extract key concept
        key_concept = self._extract_field(block, ["key concept", "konsep", "concept"])

        # Extract difficulty
        difficulty = self._extract_field(block, ["difficulty", "level"], default="medium")

        return QuizQuestion(
            id=question_id,
            type=q_type.value if isinstance(q_type, Enum) else q_type,
            question=question_text,
            options=options,
            correct_answer=correct_answer,
            explanation=explanation,
            key_concept=key_concept,
            difficulty=difficulty or "medium",
        )

    def _detect_question_type(self, block: str) -> QuestionType:
        """Detect the type of question from the block."""
        block_lower = block.lower()

        if "true" in block_lower and "false" in block_lower:
            return QuestionType.TRUE_FALSE
        elif any(x in block_lower for x in ["fill", "blank", "huruf", "kosong"]):
            return QuestionType.FILL_BLANK
        elif any(x in block_lower for x in ["code", "coding", "bug", "fix", "snippet"]):
            return QuestionType.CODE_CHALLENGE
        elif any(x in block_lower for x in ["a)", "b)", "c)", "d)", "a.", "b.", "c.", "d."]):
            return QuestionType.MCQ
        else:
            return QuestionType.MCQ  # Default

    def _extract_question_text(self, block: str) -> str:
        """Extract the main question text."""
        import re

        # Remove answer markers
        text = block

        # Remove answer line
        answer_patterns = [
            r"(?:jawaban|answer|correct)[\s:]+[A-D0-9\(\)]+",
            r"✅\s*[A-D]",
            r"✓\s*[A-D]",
        ]
        for pattern in answer_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)

        # Get first meaningful line as question
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        if lines:
            # Skip very short lines or bullet points
            for line in lines:
                if len(line) > 10 and not line.startswith(("•", "-", "*")):
                    # Remove question number prefix
                    cleaned = re.sub(r"^(Q?\d+[\.\)]\s*)", "", line)
                    return cleaned.strip()

        return text[:500]  # Fallback

    def _extract_options(self, block: str) -> List[str]:
        """Extract answer options from MCQ."""
        import re

        options = []

        # Pattern: A) Option text, B) Option text, etc.
        pattern = r"([A-D])[\)\.]\s*(.+?)(?=\n[A-D][\)\.]|$)"

        matches = re.findall(pattern, block, re.DOTALL)
        for letter, content in matches:
            options.append(f"{letter}) {content.strip()}")

        return options

    def _extract_answer(self, block: str, q_type: QuestionType, options: List[str]) -> Optional[Any]:
        """Extract the correct answer."""
        import re

        # Try different patterns
        patterns = [
            r"(?:jawaban|answer|correct)[\s:]+([A-D0-9]+)",
            r"✅\s*([A-D])",
            r"✓\s*([A-D])",
            r"\*\*([A-D])\*\*",
        ]

        for pattern in patterns:
            match = re.search(pattern, block, re.IGNORECASE)
            if match:
                answer = match.group(1).upper()
                if q_type == QuestionType.TRUE_FALSE:
                    return answer in ["TRUE", "T", "BENAR", "B"]
                elif options:
                    # Return index
                    for i, opt in enumerate(options):
                        if opt.startswith(f"{answer})"):
                            return i
                return answer

        return None

    def _extract_field(self, block: str, keywords: List[str], default: str = "") -> str:
        """Extract a field value by keyword."""
        import re

        block_lower = block.lower()

        for keyword in keywords:
            pattern = rf"(?:{keyword})[\s:]+([^\n]+)"
            match = re.search(pattern, block, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return default


def _generate_quiz_json(
    topic: str,
    level: str,
    num_questions: int,
    quiz_type: str,
    weak_areas: str = None,
    previous_questions: list[str] = None,
) -> QuizResult:
    """
    Generate a structured quiz with JSON output.

    Args:
        topic: Quiz topic
        level: Knowledge level
        num_questions: Number of questions
        quiz_type: Type of quiz (mixed, mcq, true_false, fill_blank, code_challenge)
        weak_areas: Optional weak areas to focus on
        previous_questions: List of previously asked questions to avoid repetition

    Returns:
        QuizResult with structured questions
    """
    from app.config import config

    # Build prompt for JSON quiz generation
    prompt = f"""Buatkan quiz interaktif untuk topik '{topic}' (level: {level}).

FORMAT OUTPUT: JSON SAJA, TANPA TEKS LAIN. Format:

{{
  "quiz_title": "{topic}",
  "level": "{level}",
  "questions": [
    {{
      "id": 1,
      "type": "mcq",
      "question": "Pertanyaan di sini",
      "options": ["A) Opsi pertama", "B) Opsi kedua", "C) Opsi ketiga", "D) Opsi keempat"],
      "correct_answer": 0,
      "explanation": "Penjelasan jawaban di sini",
      "key_concept": "Konsep kunci yang diuji",
      "difficulty": "easy"
    }}
  ]
}}

ATURAN:
1. JSON SAJA, TANPA markdown code block atau teks tambahan
2. type bisa: "mcq", "true_false", "fill_blank", "code_challenge"
3. correct_answer untuk MCQ: index (0=A, 1=B, 2=C, 3=D)
4. correct_answer untuk true_false: boolean (true/false)
5. explanation HARUS ada untuk setiap soal
6. difficulty: "easy", "medium", atau "hard"
7. key_concept: konsep utama yang diuji

"""

    # Add quiz type instructions
    if quiz_type == "mcq":
        prompt += "Hanya gunakan tipe MCQ (Multiple Choice).\n"
    elif quiz_type == "true_false":
        prompt += "Hanya gunakan tipe true_false.\n"
    elif quiz_type == "fill_blank":
        prompt += "Hanya gunakan tipe fill_blank.\n"
    elif quiz_type == "code_challenge":
        prompt += "Hanya gunakan tipe code_challenge.\n"
    else:  # mixed
        prompt += "Campurkan tipe MCQ, true_false, dan fill_blank.\n"

    # Add weak areas if provided
    if weak_areas and weak_areas != "none":
        prompt += f"\nFokus pada area lemah: {weak_areas}\n"
        
    if previous_questions and len(previous_questions) > 0:
        prompt += "\nPENTING! USER TELAH MENGERJAKAN SOAL-SOAL BERIKUT SEBELUMNYA. JANGAN ULANGI PERTANYAAN INI:\n"
        for i, q in enumerate(previous_questions, 1):
            prompt += f"- {q}\n"
        prompt += "BUAT PERTANYAAN BARU YANG SEPENUHNYA BERBEDA TAPI MASIH DALAM TOPIK YANG SAMA.\n"

    prompt += f"\nJumlah soal: {num_questions}"

    # Call Groq LLM
    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.5,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah expert assessment designer. "
            "Buat quiz JSON yang valid dan bisa di-parse. "
            "Tidak boleh ada teks di luar JSON. Respons harus JSON valid."
        )),
        HumanMessage(content=prompt),
    ]

    response = llm.invoke(messages)
    content = response.content.strip()

    # Remove markdown code block if present
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    # Parse JSON
    try:
        data = json.loads(content)
        return _build_quiz_result_from_dict(data, topic, level)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}, content: {content[:200]}")
        # Fallback: try to extract JSON from text
        import re
        json_match = re.search(r"\{[\s\S]+\}", content)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return _build_quiz_result_from_dict(data, topic, level)
            except Exception:
                pass
        raise ValueError(f"Invalid JSON response: {content[:100]}")


def _build_quiz_result_from_dict(data: Dict[str, Any], topic: str, level: str) -> QuizResult:
    """Build QuizResult from parsed JSON dict."""
    questions = []

    for idx, q_data in enumerate(data.get("questions", []), 1):
        question = QuizQuestion(
            id=idx,
            type=q_data.get("type", "mcq"),
            question=q_data.get("question", ""),
            options=q_data.get("options"),
            correct_answer=q_data.get("correct_answer"),
            explanation=q_data.get("explanation", ""),
            key_concept=q_data.get("key_concept", ""),
            difficulty=q_data.get("difficulty", "medium"),
        )
        questions.append(question)

    return QuizResult(
        topic=topic,
        level=level,
        questions=questions,
        metadata=data.get("metadata", {}),
    )


@tool
def generate_quiz_json(
    topic: str,
    level: str = "beginner",
    num_questions: int = 5,
    quiz_type: str = "mixed",
    weak_areas: Optional[str] = None,
    previous_questions: Optional[list[str]] = None,
) -> str:
    """Generate a structured quiz in JSON format.

    Creates an interactive quiz with structured questions that can be
    parsed for UI display and auto-scoring.

    Args:
        topic: The topic to create quiz questions for
        level: Knowledge level — beginner, intermediate, advanced, expert
        num_questions: Number of questions to generate (1-20, default: 5)
        quiz_type: Question type — mcq, true_false, fill_blank, code_challenge, mixed
        weak_areas: Optional comma-separated weak areas to focus on
        previous_questions: Optional list of previous questions to avoid repeating

    Returns:
        JSON string with structured quiz data. Parse with json.loads() to get:
        {
            "topic": "...",
            "level": "...",
            "questions": [...],
            "total_questions": 5,
            "types": ["mcq", "true_false"]
        }
    """
    try:
        quiz = _generate_quiz_json(
            topic=topic,
            level=level,
            num_questions=num_questions,
            quiz_type=quiz_type,
            weak_areas=weak_areas,
            previous_questions=previous_questions,
        )
        return quiz.to_json()
    except Exception as e:
        logger.error(f"Quiz generation error: {e}")
        # Return error as JSON
        return json.dumps({
            "error": str(e),
            "topic": topic,
            "level": level,
            "questions": [],
        })


@tool
def generate_quiz_markdown(
    topic: str,
    level: str = "beginner",
    num_questions: int = 5,
    quiz_type: str = "mixed",
    weak_areas: Optional[str] = None,
) -> str:
    """Generate a quiz in markdown format for display.

    Same as generate_quiz_json but outputs markdown with correct answers
    shown (for admin/review purposes).

    Args:
        topic: The topic to create quiz questions for
        level: Knowledge level — beginner, intermediate, advanced, expert
        num_questions: Number of questions to generate (1-20, default: 5)
        quiz_type: Question type — mcq, true_false, fill_blank, code_challenge, mixed
        weak_areas: Optional comma-separated weak areas to focus on

    Returns:
        Markdown-formatted quiz string
    """
    try:
        quiz = _generate_quiz_json(
            topic=topic,
            level=level,
            num_questions=num_questions,
            quiz_type=quiz_type,
            weak_areas=weak_areas,
        )
        return quiz.to_markdown()
    except Exception as e:
        logger.error(f"Quiz markdown generation error: {e}")
        return f"# Quiz Error\n\nFailed to generate quiz: {str(e)}"


def parse_quiz_json(json_str: str) -> Optional[QuizResult]:
    """
    Parse a JSON string into a QuizResult.

    Usage:
        result = parse_quiz_json(api_response)
        for q in result.questions:
            print(f"Q{q.id}: {q.question}")
            print(f"Options: {q.options}")
    """
    try:
        data = json.loads(json_str)
        return _build_quiz_result_from_dict(data, data.get("topic", ""), data.get("level", ""))
    except Exception as e:
        logger.error(f"Quiz parse error: {e}")
        return None