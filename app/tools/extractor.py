"""
Content Extractor for Learning Resources.

Specialized extractor for common learning platforms:
- Documentation sites (MDN, official docs)
- Video platforms (YouTube, Coursera descriptions)
- Article platforms (Medium, Dev.to, blog posts)
- Course platforms (Udemy, edX, Codecademy)
- Code platforms (GitHub, Stack Overflow)

Uses Playwright for JavaScript-rendered content and provides
structured extraction for different content types.
"""

import logging
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ContentType(Enum):
    """Types of content that can be extracted."""
    DOCUMENTATION = "documentation"
    TUTORIAL = "tutorial"
    ARTICLE = "article"
    VIDEO_DESCRIPTION = "video_description"
    COURSE_OVERVIEW = "course_overview"
    CODE_SNIPPET = "code_snippet"
    QNA = "qna"  # Q&A content (Stack Overflow, etc.)
    UNKNOWN = "unknown"


@dataclass
class ExtractedResource:
    """Structured representation of an extracted learning resource."""
    url: str
    title: str
    content_type: ContentType
    content: str
    summary: str
    topics: List[str]
    difficulty_relevance: str
    metadata: Dict[str, Any]
    related_links: List[Dict[str, str]]
    code_blocks: List[str]
    images: List[str]
    language: str = "en"


class ResourceExtractor:
    """
    Specialized content extractor for learning resources.

    Analyzes page structure and applies appropriate extraction strategies
    based on the detected content type.
    """

    # Patterns for identifying content types
    CONTENT_TYPE_PATTERNS = {
        ContentType.DOCUMENTATION: [
            r"docs\.",
            r"documentation",
            r"api\.reference",
            r"developer\.docs",
            r"\.readthedocs",
        ],
        ContentType.TUTORIAL: [
            r"tutorial",
            r"guide",
            r"how-to",
            r"getting-started",
            r"learn",
        ],
        ContentType.VIDEO_DESCRIPTION: [
            r"youtube\.com",
            r"youtu\.be",
            r"vimeo\.com",
            r"coursera\.org/lecture",
            r"udemy\.com/course",
        ],
        ContentType.COURSE_OVERVIEW: [
            r"coursera\.org",
            r"edx\.org",
            r"udemy\.com",
            r"codecademy\.com",
            r"pluralsight\.com",
        ],
        ContentType.ARTICLE: [
            r"medium\.com",
            r"dev\.to",
            r"blog\.",
            r"substack\.com",
            r"hashnode\.com",
        ],
        ContentType.CODE_SNIPPET: [
            r"github\.com",
            r"stackoverflow\.com",
            r"gist\.github",
            r"replit\.com",
        ],
        ContentType.QNA: [
            r"stackoverflow\.com/questions",
            r"stackexchange\.com",
            r"quora\.com",
            r"reddit\.com/r/",
        ],
    }

    # Platform-specific extraction strategies
    PLATFORM_SELECTORS = {
        "github.com": {
            "content_selectors": ["article", ".markdown-body", ".readme"],
            "code_selector": "pre, code",
            "title_selector": "h1",
            "description_selector": ".markdown-body p",
        },
        "stackoverflow.com": {
            "content_selectors": [".s-prose", ".answer", "#question"],
            "code_selector": "pre.code-block, code",
            "title_selector": ".question-hyperlink",
            "description_selector": ".s-prose",
        },
        "medium.com": {
            "content_selectors": ["article", ".post-content"],
            "code_selector": "pre, code",
            "title_selector": "h1",
            "description_selector": "p",
        },
        "dev.to": {
            "content_selectors": ["article", ".crayons-article__body"],
            "code_selector": "pre", "title_selector": "h1",
        },
        "docs.python.org": {
            "content_selectors": [".body", "#documentation"],
            "code_selector": "pre.notranslate",
            "title_selector": "h1",
        },
        "developer.mozilla.org": {
            "content_selectors": ["article", "#content"],
            "code_selector": "pre",
            "title_selector": "h1",
        },
        "youtube.com": {
            "content_selectors": ["#description"],
            "code_selector": None,
            "title_selector": "h1",
        },
    }

    def __init__(self):
        """Initialize the resource extractor."""
        self.logger = logging.getLogger(__name__)

    def detect_content_type(self, url: str, title: str = "") -> ContentType:
        """
        Detect the content type based on URL and title.

        Args:
            url: URL of the resource
            title: Page title (optional)

        Returns:
            Detected ContentType
        """
        combined = f"{url} {title}".lower()

        for content_type, patterns in self.CONTENT_TYPE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, combined):
                    return content_type

        return ContentType.UNKNOWN

    def get_platform_selectors(self, url: str) -> Dict[str, Any]:
        """
        Get platform-specific selectors for content extraction.

        Args:
            url: URL of the resource

        Returns:
            Dict with selectors for this platform
        """
        from urllib.parse import urlparse
        domain = urlparse(url).netloc

        for platform, selectors in self.PLATFORM_SELECTORS.items():
            if platform in domain:
                return selectors

        return {
            "content_selectors": ["article", "main", "#content", ".content"],
            "code_selector": "pre, code",
            "title_selector": "h1",
        }

    async def extract_from_scraped(self, scraped_data: Dict[str, Any]) -> ExtractedResource:
        """
        Convert scraped page data into a structured ExtractedResource.

        Args:
            scraped_data: Output from PlaywrightScraper.scrape_page()

        Returns:
            ExtractedResource with structured content
        """
        url = scraped_data.get("url", "")
        title = scraped_data.get("title", "")
        content = scraped_data.get("content", "")
        links = scraped_data.get("links", [])
        images = scraped_data.get("images", [])
        metadata = scraped_data.get("metadata", {})

        content_type = self.detect_content_type(url, title)

        # Extract code blocks
        code_blocks = self._extract_code_blocks(content)

        # Generate summary
        summary = self._generate_summary(content, content_type)

        # Extract topics
        topics = self._extract_topics(content, title)

        # Determine difficulty relevance
        difficulty = self._assess_difficulty(content, title)

        # Get related links
        related_links = [
            {"url": link["url"], "text": link["text"]}
            for link in links[:10]  # Top 10 related links
            if self._is_related_link(link["url"], url)
        ]

        return ExtractedResource(
            url=url,
            title=title,
            content_type=content_type,
            content=content,
            summary=summary,
            topics=topics,
            difficulty_relevance=difficulty,
            metadata=metadata,
            related_links=related_links,
            code_blocks=code_blocks,
            images=[img["url"] for img in images[:5]],  # Top 5 images
        )

    def _extract_code_blocks(self, content: str) -> List[str]:
        """Extract code blocks from content."""
        code_patterns = [
            r"```[\s\S]*?```",
            r"`[^`]+`",
            r"(?:def|class|function|const|let|var)\s+\w+\s*\([^)]*\)\s*\{[^}]+\}",
        ]

        code_blocks = []
        for pattern in code_patterns:
            matches = re.findall(pattern, content)
            code_blocks.extend([self._clean_code_block(block) for block in matches])

        return list(set(code_blocks))[:10]  # Unique, max 10

    def _clean_code_block(self, block: str) -> str:
        """Clean a code block by removing markdown formatting."""
        if block.startswith("```"):
            lines = block.split("\n")
            return "\n".join(lines[1:-1])
        return block.strip("`").strip()

    def _generate_summary(self, content: str, content_type: ContentType) -> str:
        """
        Generate a summary of the content.

        Uses first 3 paragraphs or first 500 characters.
        """
        if not content:
            return ""

        # Split into paragraphs
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]

        if paragraphs:
            # Use first 3 paragraphs, truncated to 500 chars
            summary_parts = paragraphs[:3]
            summary = " ".join(summary_parts)

            if len(summary) > 500:
                summary = summary[:500] + "..."

            return summary

        return content[:500] + ("..." if len(content) > 500 else "")

    def _extract_topics(self, content: str, title: str) -> List[str]:
        """
        Extract topics/tags from content.

        Uses common programming/learning keywords and title words.
        """
        keywords = [
            "python", "javascript", "java", "c++", "rust", "go", "typescript",
            "react", "node.js", "django", "flask", "express",
            "api", "rest", "graphql", "http", "websocket",
            "database", "sql", "postgresql", "mongodb", "redis",
            "docker", "kubernetes", "devops", "ci/cd",
            "machine learning", "deep learning", "ai", "nlp",
            "git", "github", "version control",
            "testing", "unittest", "pytest", "jest",
            "async", "concurrency", "multithreading",
            "authentication", "authorization", "jwt", "oauth",
            "deployment", "cloud", "aws", "gcp", "azure",
        ]

        combined_text = f"{content} {title}".lower()
        found_topics = [kw for kw in keywords if kw in combined_text]

        return found_topics[:10]

    def _assess_difficulty(self, content: str, title: str) -> str:
        """
        Assess the difficulty level of the content.

        Looks for indicators like:
        - Beginner: "introduction", "basics", "getting started"
        - Intermediate: "advanced", "practical", "example"
        - Advanced: "deep dive", "architecture", "patterns"
        """
        combined = f"{content} {title}".lower()

        beginner_indicators = [
            "introduction", "basics", "getting started", "beginner",
            "fundamentals", "first steps", "introduction to",
        ]
        intermediate_indicators = [
            "intermediate", "advanced", "practical", "example",
            "real-world", "best practices", "optimization",
        ]
        advanced_indicators = [
            "expert", "architecture", "design patterns", "enterprise",
            "scalability", "performance optimization", "deep dive",
            "internals", "under the hood",
        ]

        beginner_score = sum(1 for i in beginner_indicators if i in combined)
        intermediate_score = sum(1 for i in intermediate_indicators if i in combined)
        advanced_score = sum(1 for i in advanced_indicators if i in combined)

        # Code complexity as secondary indicator
        code_indicators = len(re.findall(r"```[\s\S]*?```", content))
        complexity_score = min(code_indicators // 5, 3)  # Cap at 3

        total_advanced = advanced_score + complexity_score

        if total_advanced > 2:
            return "advanced"
        elif intermediate_score > 1:
            return "intermediate"
        else:
            return "beginner"

    def _is_related_link(self, link_url: str, source_url: str) -> bool:
        """
        Determine if a link is related to the source content.

        Args:
            link_url: URL of the potential related link
            source_url: URL of the source page

        Returns:
            True if the link is likely related
        """
        from urllib.parse import urlparse

        source_domain = urlparse(source_url).netloc
        link_domain = urlparse(link_url).netloc

        # Same domain = related
        if source_domain == link_domain:
            return True

        # Common learning resource domains are related
        related_domains = [
            "github.com", "stackoverflow.com", "medium.com",
            "dev.to", "docs.python.org", "developer.mozilla.org",
            "w3schools.com", "tutorialspoint.com", "geeksforgeeks.org",
        ]

        return any(domain in link_domain for domain in related_domains)


# Singleton instance
_extractor: Optional[ResourceExtractor] = None


def get_extractor() -> ResourceExtractor:
    """Get or create the singleton extractor instance."""
    global _extractor
    if _extractor is None:
        _extractor = ResourceExtractor()
    return _extractor