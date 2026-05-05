"""
Tool: search_learning_resources

Researcher Agent tool — searches and curates learning resources
using DuckDuckGo search + Playwright web scraping for full content extraction.

Features:
- DuckDuckGo search for initial resource discovery
- Playwright-based web scraping for full page content
- Structured content extraction for different content types
- Automatic topic and difficulty detection
- Code block extraction for programming resources
"""

import logging
import asyncio
from typing import Optional, List, Dict, Any

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


def _duckduckgo_search(query: str, max_results: int = 5) -> list:
    """Perform a DuckDuckGo web search."""
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS

        results = []
        with DDGS() as ddgs:
            for attempt in range(3):  # Retry up to 3 times
                try:
                    results = list(ddgs.text(query, max_results=max_results))
                    break
                except Exception as e:
                    if attempt < 2:
                        import time
                        time.sleep(1)  # Wait before retry
                        continue
                    logger.warning(f"DuckDuckGo search failed after retries: {e}")
                    return []
        return results
    except Exception as e:
        logger.error(f"DuckDuckGo search error: {e}")
        return []


def _scrape_with_playwright(url: str) -> Optional[Dict[str, Any]]:
    """
    Scrape a URL using Playwright for full content extraction.

    Returns structured data with content, metadata, and related resources.

    Args:
        url: URL to scrape

    Returns:
        Dict with scraped content or None on failure
    """
    try:
        from app.tools.scraper import scrape_url_sync
        from app.tools.extractor import get_extractor, ExtractedResource

        # Scrape the page
        scraped_data = scrape_url_sync(url, extract_links=True)

        if not scraped_data.get("success"):
            logger.warning(f"Failed to scrape {url}: {scraped_data.get('error', 'Unknown error')}")
            return None

        # Extract structured content
        extractor = get_extractor()

        # Run extraction in sync context
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Use ThreadPoolExecutor if already in async context
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(
                        asyncio.run,
                        extractor.extract_from_scraped(scraped_data)
                    )
                    resource = future.result()
            else:
                resource = asyncio.run(extractor.extract_from_scraped(scraped_data))
        except Exception:
            # Fallback: create resource directly from scraped data
            resource = ExtractedResource(
                url=scraped_data.get("url", ""),
                title=scraped_data.get("title", ""),
                content_type=extractor.detect_content_type(
                    scraped_data.get("url", ""),
                    scraped_data.get("title", "")
                ),
                content=scraped_data.get("content", ""),
                summary=scraped_data.get("content", "")[:500],
                topics=[],
                difficulty_relevance="intermediate",
                metadata=scraped_data.get("metadata", {}),
                related_links=scraped_data.get("links", [])[:5],
                code_blocks=[],
                images=[],
            )

        return {
            "url": resource.url,
            "title": resource.title,
            "content_type": resource.content_type.value,
            "content": resource.content,
            "summary": resource.summary,
            "topics": resource.topics,
            "difficulty": resource.difficulty_relevance,
            "code_blocks": resource.code_blocks,
            "related_links": resource.related_links,
            "word_count": len(resource.content.split()),
        }

    except ImportError as e:
        logger.warning(f"Playwright not available: {e}")
        return None
    except Exception as e:
        logger.error(f"Playwright scrape error for {url}: {e}")
        return None


@tool
def search_learning_resources(
    topic: str,
    level: str = "beginner",
    format_preference: str = "all",
    max_resources: int = 8,
    scrape_content: bool = True,
) -> str:
    """Search and curate the best learning resources for a topic.

    Searches the web for high-quality learning materials (articles, videos,
    courses, documentation) using DuckDuckGo search, then uses Playwright
    to scrape full content from the most promising resources.

    Args:
        topic: The learning topic to search resources for
        level: Knowledge level — beginner, intermediate, advanced, expert
        format_preference: Preferred format — article, video, course,
                          documentation, book, all
        max_resources: Maximum number of resources to return (default: 8)
        scrape_content: Whether to scrape full content from found URLs
                        (slower but provides richer content)

    Returns:
        A curated list of learning resources with titles, URLs,
        descriptions, type, and cost (free/paid). If scrape_content=True,
        also includes content summaries and related links.
    """
    from app.config import config

    # Build search queries for different resource types
    # Use simpler, more direct queries that return results
    query_mapping = {
        "article": f"{topic} tutorial article",
        "video": f"{topic} tutorial video",
        "course": f"{topic} course free online",
        "documentation": f"{topic} documentation guide",
        "book": f"{topic} book pdf free",
        "all": f"{topic} tutorial beginner",
    }

    # Get queries based on preference
    if format_preference == "all":
        queries = [
            query_mapping["article"],
            query_mapping["course"],
            query_mapping["book"],
        ]
    else:
        queries = [query_mapping.get(format_preference, query_mapping["all"])]

    # Perform search
    all_results = []
    seen_urls = set()

    for query in queries:
        results = _duckduckgo_search(query, max_results=5)
        for result in results:
            url = result.get("href", result.get("link", ""))
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_results.append({
                    "title": result.get("title", "Untitled"),
                    "url": url,
                    "snippet": result.get("body", result.get("snippet", "")),
                    "source": "duckduckgo",
                })

    if not all_results:
        return "Tidak ada hasil pencarian web yang ditemukan. Pastikan koneksi internet tersedia."

    # Limit results
    all_results = all_results[:max_resources]

    # Scrape content from top resources if enabled
    scraped_resources = []
    if scrape_content:
        logger.info(f"Scraping content from {len(all_results)} resources...")

        for result in all_results:
            scraped = _scrape_with_playwright(result["url"])
            if scraped:
                # Merge search result with scraped content
                scraped_resources.append({
                    "search_result": result,
                    "scraped": scraped,
                })
            else:
                # Use only search result if scraping failed
                scraped_resources.append({
                    "search_result": result,
                    "scraped": None,
                })

    # Format results for LLM curation
    if scrape_content and scraped_resources and any(item.get("scraped") for item in scraped_resources):
        
        # Auto-ingest to RAG knowledge base
        try:
            from app.tools.rag import get_rag_helper
            rag = get_rag_helper()
            ingested_count = 0
            
            for item in scraped_resources:
                scraped = item.get("scraped")
                if scraped and scraped.get("content"):
                    metadata = {
                        "source": scraped.get("url"),
                        "title": scraped.get("title") or item["search_result"].get("title"),
                        "topic": topic,
                        "type": "auto_scraped"
                    }
                    if rag.load_text_content(scraped["content"], metadata=metadata):
                        ingested_count += 1
            
            if ingested_count > 0:
                logger.info(f"Successfully auto-ingested {ingested_count} resources into RAG knowledge base.")
        except Exception as e:
            logger.warning(f"Failed to auto-ingest scraped content to RAG: {e}")

        formatted_results = []
        for i, item in enumerate(scraped_resources, 1):
            search = item["search_result"]
            scraped = item["scraped"]

            entry = f"""
{i}. **{search['title']}**
   URL: {search['url']}
   Snippet: {search['snippet'][:200]}..."""

            if scraped:
                entry += f"""
   Content Summary: {scraped.get('summary', 'N/A')[:200]}...
   Topics: {', '.join(scraped.get('topics', [])[:5]) or 'N/A'}
   Difficulty: {scraped.get('difficulty', 'intermediate')}
   Content Type: {scraped.get('content_type', 'unknown')}
   Related Links: {len(scraped.get('related_links', []))} found
   Code Blocks: {len(scraped.get('code_blocks', []))} found
   Word Count: {scraped.get('word_count', 0)} words"""

            formatted_results.append(entry)

        search_results_text = "\n\n".join(formatted_results)

        curation_instruction = """
1. Evaluasi setiap resource berdasarkan:
   - Kualitas dan kelengkapan konten
   - Relevansi dengan topik dan level pengguna
   - Kelengkapan informasi (ada summary, topics, difficulty)
   - Jumlah related links (menunjukkan credibility)
2. Prioritaskan resource yang:
   - Memiliki content summary yang relevan
   - Topics yang match dengan yang dicari
   - Difficulty sesuai dengan level
3. Organisir dalam format tabel yang rapi:
   | # | Tipe | Judul | URL | Difficulty | Topics | Ringkasan | Gratis/Bayar |
4. Tambahkan 1-2 rekomendasi tambahan yang kamu ketahui
5. Tandai resource dengan konten paling lengkap (Recommended)"""
    else:
        # Simple format without scraping
        formatted_results = []
        for i, result in enumerate(all_results, 1):
            formatted_results.append(
                f"{i}. **{result['title']}**\n"
                f"   URL: {result['url']}\n"
                f"   Preview: {result['snippet'][:200]}..."
            )
        search_results_text = "\n\n".join(formatted_results)

        curation_instruction = """
1. Evaluasi setiap resource berdasarkan kualitas dan relevansi
2. Organisir dalam format tabel:
   | # | Tipe | Judul | URL | Keterangan | Gratis/Bayar |
3. Tambahkan rekomendasi tambahan jika perlu
4. Prioritaskan resource gratis"""

    # Call Groq LLM to curate the results
    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.6,
    )

    messages = [
        SystemMessage(content=(
            "Kamu adalah research specialist yang mengkurasi resource belajar. "
            "Evaluasi dan organisir resource berdasarkan kualitas, relevansi, "
            "dan kesesuaian dengan level pengguna. "
            "Gunakan markdown table untuk output. "
            "Respond dalam bahasa Indonesia."
        )),
        HumanMessage(content=(
            f"Kurasi resource belajar berikut untuk topik '{topic}' "
            f"(level: {level}, format: {format_preference}):\n\n"
            f"HASIL PENCARIAN WEB DAN SCRAPING:\n{search_results_text}\n\n"
            f"{curation_instruction}"
        )),
    ]

    response = llm.invoke(messages)
    return response.content