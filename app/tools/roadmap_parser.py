"""
Roadmap Parser — extracts structured data from LLM-generated roadmap text.

Parses markdown/text roadmap output into structured data that can be saved
to the roadmap_topics table in the database.

Features:
- Parse week-by-week structure
- Extract topic names, descriptions, estimated hours
- Handle various markdown formats (tables, lists, headings)
- Support sub-topics with their own time estimates
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ParseStatus(Enum):
    """Status of parsing operation."""
    SUCCESS = "success"
    PARTIAL = "partial"  # Some content couldn't be parsed
    FAILED = "failed"


@dataclass
class ParsedTopic:
    """Structured representation of a parsed topic."""
    week_number: int
    topic_name: str
    description: str
    estimated_hours: float
    sub_topics: List[Dict[str, Any]]
    sort_order: int
    milestone: Optional[str] = None
    prerequisites: List[str] = None

    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []


@dataclass
class ParseResult:
    """Result of roadmap parsing operation."""
    status: ParseStatus
    topics: List[ParsedTopic]
    total_weeks: int
    total_hours: float
    error_message: Optional[str] = None

    @property
    def success_count(self) -> int:
        return len(self.topics)


class RoadmapParser:
    """
    Parser for LLM-generated roadmaps.

    Handles various formats:
    - Markdown tables: | Week | Topic | Sub-Topics | Hours |
    - Numbered lists: 1. Week 1: Topic Name
    - Heading-based: ## Week 1: Topic Name

    Examples of input formats:

    Format 1 (Markdown Table):
    | Minggu | Topik | Sub-Topik & Durasi | Milestone |
    |--------|-------|-------------------|-----------|
    | 1-2 | HTTP & API | HTTP methods (3 jam), REST (4 jam) | Quiz Week 2 |

    Format 2 (Numbered):
    1. Minggu 1-2: HTTP & API Basics
       - HTTP Methods (3 jam)
       - REST API Concepts (4 jam)

    Format 3 (Headings):
    ## Minggu 1: HTTP & API Basics
    Durasi: 10 jam
    Topik: HTTP Methods, REST API, Status Codes
    """

    # Patterns for parsing different formats
    WEEK_PATTERNS = [
        # Pattern: "Minggu 1-2" or "Week 1-2" or "Minggu 1" or "Week 1"
        r"(?:minggu|week)[_\s]+(\d+)(?:-(\d+))?",
        # Pattern: "Week 1" alone
        r"(?:^|\n)(?:minggu|week)[_\s]*(\d+)(?:\s*:|\s+-|\s+\|)",
    ]

    HOURS_PATTERNS = [
        # Pattern: "12 jam", "10 hours", "3h", "2 jam/minggu"
        r"(\d+(?:\.\d+)?)\s*(?:jam|hours?|h|j)",
        # Pattern: "(3 jam)", "[4h]", etc.
        r"\((\d+(?:\.\d+)?)\s*(?:jam|hours?|h)\)",
        # Pattern: "Duration: 10 jam"
        r"(?:durasi|duration)[\s:]+(\d+(?:\.\d+)?)",
    ]

    TOPIC_NAME_PATTERNS = [
        # After week number: "Minggu 1: Python Basics"
        r"(?:minggu|week)\s*\d+(?:-?\d*)?[\s:]+(.+?)(?:\n|$)",
        # Markdown table row: "| 1 | Topic Name |"
        r"^\s*\d+\s*\|?\s*(.+?)\s*\|",
        # Numbered list: "1. Topic Name"
        r"^\s*\d+\.\s*(.+?)(?:\n|$)",
    ]

    SUBTOPIC_PATTERNS = [
        # Dash list: "- HTTP Methods (3 jam)"
        r"[-•*]\s*(.+?)\s*(?:\((\d+(?:\.\d+)?)\s*(?:jam|hours?|h)\)|$)",
        # Bullet list: "• GET method"
        r"[•]\s*(.+?)(?:\n|$)",
    ]

    def __init__(self):
        """Initialize the roadmap parser."""
        self.logger = logging.getLogger(__name__)

    def parse(self, roadmap_text: str) -> ParseResult:
        """
        Parse a roadmap text into structured topics.

        Args:
            roadmap_text: Raw text output from LLM roadmap generation

        Returns:
            ParseResult with list of ParsedTopic objects
        """
        if not roadmap_text or not roadmap_text.strip():
            return ParseResult(
                status=ParseStatus.FAILED,
                topics=[],
                total_weeks=0,
                total_hours=0.0,
                error_message="Empty roadmap text",
            )

        try:
            # Try different parsing strategies
            topics = []

            # Strategy 1: Markdown table format
            topics = self._parse_markdown_table(roadmap_text)
            if topics:
                return self._create_result(topics)

            # Strategy 2: Numbered list format
            topics = self._parse_numbered_list(roadmap_text)
            if topics:
                return self._create_result(topics)

            # Strategy 3: Heading-based format
            topics = self._parse_heading_format(roadmap_text)
            if topics:
                return self._create_result(topics)

            # Strategy 4: Fallback - extract what we can
            topics = self._extract_topics_fallback(roadmap_text)
            if topics:
                return ParseResult(
                    status=ParseStatus.PARTIAL,
                    topics=topics,
                    total_weeks=len(set(t.week_number for t in topics)),
                    total_hours=sum(t.estimated_hours for t in topics),
                    error_message="Parsed with fallback method - some details may be missing",
                )

            return ParseResult(
                status=ParseStatus.FAILED,
                topics=[],
                total_weeks=0,
                total_hours=0.0,
                error_message="Could not parse roadmap format",
            )

        except Exception as e:
            self.logger.error(f"Roadmap parsing error: {e}")
            return ParseResult(
                status=ParseStatus.FAILED,
                topics=[],
                total_weeks=0,
                total_hours=0.0,
                error_message=str(e),
            )

    def _parse_markdown_table(self, text: str) -> List[ParsedTopic]:
        """Parse markdown table format."""
        topics = []

        # Find table rows
        lines = text.split("\n")
        table_rows = []

        for line in lines:
            stripped = line.strip()
            # Must contain | character
            if "|" not in stripped:
                continue
            # Skip separator lines like |---|---|---|
            if re.match(r"^\|[\s\-:]*\|", stripped):
                continue
            # Skip empty lines
            if not stripped:
                continue
            table_rows.append(stripped)

        # First row is usually header, skip it
        if table_rows:
            table_rows = table_rows[1:]  # Skip header

        if not table_rows:
            return []

        # Parse each row
        for idx, row in enumerate(table_rows):
            parts = [p.strip() for p in row.split("|")]
            # Filter empty parts
            parts = [p for p in parts if p]

            if len(parts) < 2:
                continue

            # Extract week number (first column)
            week_match = re.search(r"(\d+)(?:-(\d+))?", parts[0])
            if not week_match:
                continue

            week_num = int(week_match.group(1))
            week_end = int(week_match.group(2)) if week_match.group(2) else week_num

            # Extract topic name (second column)
            topic_name = parts[1].strip() if len(parts) > 1 else ""

            # Extract hours and sub-topics (third column usually has this)
            sub_topics_text = parts[2] if len(parts) > 2 else ""

            # Extract sub-topics with their hours
            sub_topics = self._extract_subtopics(sub_topics_text)

            # Calculate total hours
            total_hours = self._extract_hours_from_text(sub_topics_text)
            if not total_hours or total_hours == 0:
                total_hours = sum(st.get("hours", 1.0) for st in sub_topics) if sub_topics else 10.0

            # Extract milestone if available
            milestone = parts[3].strip() if len(parts) > 3 else None

            if topic_name:
                topics.append(ParsedTopic(
                    week_number=week_num,
                    topic_name=topic_name,
                    description=sub_topics_text[:200] if sub_topics_text else "",
                    estimated_hours=total_hours,
                    sub_topics=sub_topics,
                    sort_order=idx,
                    milestone=milestone if milestone and milestone != "-" else None,
                ))

        return topics

    def _parse_numbered_list(self, text: str) -> List[ParsedTopic]:
        """Parse numbered list format (1. Week 1: Topic Name)."""
        topics = []
        current_topic = None

        lines = text.split("\n")
        week_counter = 1

        for line in lines:
            # Check for week/topic header
            week_match = re.search(
                r"(?:minggu|week)\s*(\d+)(?:-(\d+))?[\s:]+(.+)",
                line,
                re.IGNORECASE
            )

            if week_match:
                # Save previous topic if exists
                if current_topic:
                    topics.append(current_topic)

                week_num = int(week_match.group(1))
                week_end = int(week_match.group(2)) if week_match.group(2) else week_num
                topic_name = week_match.group(3).strip()

                # Look for hours in subsequent lines
                sub_topics = []
                estimated_hours = 0.0

                current_topic = ParsedTopic(
                    week_number=week_num,
                    topic_name=topic_name,
                    description="",
                    estimated_hours=estimated_hours,
                    sub_topics=sub_topics,
                    sort_order=len(topics),
                )

                continue

            # Check for sub-topics under current topic
            if current_topic:
                subtopic_match = re.match(
                    r"[-•*]\s*(.+?)(?:\s*\((\d+(?:\.\d+)?)\s*(?:jam|hours?|h)\))?",
                    line.strip()
                )

                if subtopic_match:
                    name = subtopic_match.group(1).strip()
                    hours = float(subtopic_match.group(2) or 1.0)

                    current_topic.sub_topics.append({
                        "name": name,
                        "hours": hours,
                    })
                    current_topic.estimated_hours += hours

                # Check for milestone
                milestone_match = re.search(
                    r"(?:milestone|checkpoint|target)[\s:]+(.+)",
                    line,
                    re.IGNORECASE
                )
                if milestone_match:
                    current_topic.milestone = milestone_match.group(1).strip()

        # Don't forget the last topic
        if current_topic:
            topics.append(current_topic)

        return topics

    def _parse_heading_format(self, text: str) -> List[ParsedTopic]:
        """Parse heading-based format (## Week 1: Topic Name)."""
        topics = []
        current_topic = None

        lines = text.split("\n")
        idx = 0

        for line in lines:
            # Check for heading
            heading_match = re.match(
                r"^#+\s*(?:minggu|week)\s*(\d+)(?:-(\d+))?[\s:]+(.+)",
                line,
                re.IGNORECASE
            )

            if heading_match:
                # Save previous topic
                if current_topic:
                    topics.append(current_topic)

                week_num = int(heading_match.group(1))
                week_end = int(heading_match.group(2)) if heading_match.group(2) else week_num
                topic_name = heading_match.group(3).strip()

                current_topic = ParsedTopic(
                    week_number=week_num,
                    topic_name=topic_name,
                    description="",
                    estimated_hours=0.0,
                    sub_topics=[],
                    sort_order=len(topics),
                )

                # Look ahead for duration and topics
                idx = 0  # Will be incremented in for loop
                continue

            # Parse content under current topic
            if current_topic:
                # Check for duration line
                duration_match = re.search(
                    r"(?:durasi|duration|estimated)[\s:]+(\d+(?:\.\d+)?)\s*(?:jam|hours?|h)",
                    line,
                    re.IGNORECASE
                )
                if duration_match:
                    current_topic.estimated_hours = float(duration_match.group(1))
                    continue

                # Check for topics line
                if any(x in line.lower() for x in ["topik", "topics", "sub"]):
                    sub_topics = self._extract_subtopics(line)
                    current_topic.sub_topics = sub_topics
                    if not current_topic.estimated_hours:
                        current_topic.estimated_hours = sum(
                            st.get("hours", 1.0) for st in sub_topics
                        )
                    continue

                # Check for milestone
                milestone_match = re.search(
                    r"(?:milestone|checkpoint|milik)[\s:]+(.+)",
                    line,
                    re.IGNORECASE
                )
                if milestone_match:
                    current_topic.milestone = milestone_match.group(1).strip()

        # Save last topic
        if current_topic:
            topics.append(current_topic)

        return topics

    def _extract_topics_fallback(self, text: str) -> List[ParsedTopic]:
        """Fallback extraction when other methods fail."""
        topics = []

        # Find all week mentions
        week_mentions = re.findall(
            r"(?:minggu|week)\s*(\d+)(?:-(\d+))?",
            text,
            re.IGNORECASE
        )

        if not week_mentions:
            return []

        # Get distinct weeks
        weeks = sorted(set(int(w[0]) for w in week_mentions))

        for week in weeks:
            # Find content around this week
            week_pattern = rf"(?:minggu|week)\s*{week}(?:-\d+)?[\s:]+([^\n]+)"
            week_match = re.search(week_pattern, text, re.IGNORECASE)

            if week_match:
                topic_name = week_match.group(1).strip()
                # Find associated hours
                hours = self._extract_hours_from_text(text)

                topics.append(ParsedTopic(
                    week_number=week,
                    topic_name=topic_name or f"Topik Minggu {week}",
                    description="",
                    estimated_hours=hours / len(weeks) if weeks else 10.0,
                    sub_topics=[],
                    sort_order=week - 1,
                ))

        return topics

    def _extract_subtopics(self, text: str) -> List[Dict[str, Any]]:
        """Extract sub-topics with their hours from text."""
        sub_topics = []

        # Pattern: "Topic (2 jam), Another (3 jam)"
        pattern = r"([^,]+?)\s*\((\d+(?:\.\d+)?)\s*(?:jam|hours?|h)\)"

        matches = re.findall(pattern, text)
        for name, hours in matches:
            sub_topics.append({
                "name": name.strip(),
                "hours": float(hours),
            })

        # If no matches with hours, try simple dash/bullet list
        if not sub_topics:
            pattern = r"[-•*]\s*([^\n(]+)"
            matches = re.findall(pattern, text)
            for name in matches:
                sub_topics.append({
                    "name": name.strip(),
                    "hours": 1.0,  # Default 1 hour
                })

        return sub_topics

    def _extract_hours_from_text(self, text: str) -> float:
        """Extract total hours from text."""
        if not text:
            return 0.0

        total = 0.0

        # Look for patterns like "12 jam", "3 hours"
        matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:jam|hours?|h)", text, re.IGNORECASE)
        for match in matches:
            total += float(match)

        return total if total > 0 else 10.0  # Default 10 hours if not found

    def _create_result(self, topics: List[ParsedTopic]) -> ParseResult:
        """Create a ParseResult from topics list."""
        return ParseResult(
            status=ParseStatus.SUCCESS,
            topics=topics,
            total_weeks=len(set(t.week_number for t in topics)),
            total_hours=sum(t.estimated_hours for t in topics),
        )

    def topics_to_db_format(self, parsed: ParseResult, roadmap_id: str) -> List[Dict[str, Any]]:
        """
        Convert parsed topics to database-ready format.

        Args:
            parsed: ParseResult from parse()
            roadmap_id: ID of the parent roadmap

        Returns:
            List of dicts ready for database insertion
        """
        db_records = []

        for topic in parsed.topics:
            db_records.append({
                "roadmap_id": roadmap_id,
                "week_number": topic.week_number,
                "topic_name": topic.topic_name,
                "description": topic.description,
                "estimated_hours": topic.estimated_hours,
                "status": "pending",
                "sort_order": topic.sort_order,
            })

        return db_records


# Singleton instance
_parser: Optional[RoadmapParser] = None


def get_parser() -> RoadmapParser:
    """Get or create the singleton parser instance."""
    global _parser
    if _parser is None:
        _parser = RoadmapParser()
    return _parser


def parse_roadmap(roadmap_text: str) -> ParseResult:
    """
    Convenience function to parse roadmap text.

    Usage:
        result = parse_roadmap(llm_roadmap_output)
        if result.status == ParseStatus.SUCCESS:
            for topic in result.topics:
                print(f"Week {topic.week_number}: {topic.topic_name}")
    """
    return get_parser().parse(roadmap_text)