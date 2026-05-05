"""
Researcher Agent — responsible for finding and curating learning resources.

Tools:
- search_learning_resources: Web search + headless browser for resource curation
"""

from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from app.config import config
from app.tools.resources import search_learning_resources


def create_researcher_agent():
    """
    Create the Researcher Agent using LangGraph's create_react_agent.

    The Researcher handles:
    1. Searching for learning resources via DuckDuckGo
    2. Crawling web pages for content verification via headless browser
    3. Curating and organizing resources by type, quality, and relevance

    Returns:
        A compiled ReAct agent with researcher tools
    """
    model = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.6,
    )

    system_prompt = config.get_persona_prompt("researcher")

    researcher = create_react_agent(
        model=model,
        tools=[search_learning_resources],
        name="researcher",
        prompt=system_prompt,
    )

    return researcher
