"""
Tool: rag_tutor_query

Tutor Agent tool — answers questions using RAG (Retrieval-Augmented Generation)
by searching the user's uploaded documents in ChromaDB, then calling Groq LLM.
"""

import logging
from typing import Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

# Module-level RAG helper instance (lazy initialized)
_rag_helper = None


def _get_rag_helper():
    """Lazy-initialize the RAG helper singleton."""
    global _rag_helper
    if _rag_helper is None:
        from app.rag.helper import RAGHelper
        _rag_helper = RAGHelper()
    return _rag_helper


def get_rag_helper():
    """Public accessor for the RAG helper (used by API endpoints)."""
    return _get_rag_helper()


@tool
def rag_tutor_query(
    question: str,
    current_topic: str = "general",
    user_id: str = "default_user",
    session_history: Optional[str] = None,
) -> str:
    """Answer a question using uploaded study documents (RAG).

    Searches the ChromaDB vector database for relevant document chunks,
    then provides a contextual answer with source citations. Only answers
    based on the retrieved context — never fabricates information.

    Args:
        question: The user's question about their study materials
        current_topic: The topic the user is currently studying
        user_id: User identifier for session tracking
        session_history: Optional previous conversation context

    Returns:
        An answer grounded in the user's documents, with source citations
        and related topic suggestions. If no relevant documents are found,
        returns a transparent "no sources found" message.
    """
    from app.config import config

    rag = _get_rag_helper()

    # Check if there are any documents
    doc_count = rag.get_document_count()
    if doc_count == 0:
        return (
            "❌ Belum ada dokumen yang diupload ke knowledge base.\n\n"
            "Silakan upload materi belajar (PDF atau teks) terlebih dahulu "
            "melalui endpoint /api/rag/upload agar saya bisa menjawab "
            "pertanyaan berdasarkan materi kamu."
        )

    # Retrieve relevant documents with scores
    results_with_scores = rag.query_with_scores(question, k=5)

    if not results_with_scores:
        return (
            f"❌ Tidak ditemukan informasi relevan tentang '{question}' "
            f"dalam dokumen yang diupload.\n\n"
            f"Coba:\n"
            f"1. Rephrase pertanyaan kamu\n"
            f"2. Upload materi tambahan yang relevan\n"
            f"3. Pastikan dokumen sudah berhasil diupload"
        )

    # Build context from retrieved docs
    relevant_docs = []
    for content, score in results_with_scores:
        relevant_docs.append(f"[Relevance Score: {score:.3f}]\n{content}")

    context = "\n\n---\n\n".join(relevant_docs)

    # Get RAG prompt template
    prompt_template = config.get_prompt("rag_query", "base")
    if not prompt_template:
        return "Error: RAG query prompt template not found."

    formatted_prompt = prompt_template.format(
        question=question,
        current_topic=current_topic,
        context=context,
    )

    # Get user context
    user_context = ""
    try:
        from app.database.engine import SessionLocal
        from app.database import crud
        db = SessionLocal()
        user = crud.get_user(db, user_id)
        if user:
            user_context = f"\n\nStudent Profile:\n- Knowledge Level: {user.knowledge_level}\n- Learning Style: {user.learning_style}\n\nSesuaikan penjelasan dan gaya bahasamu dengan level dan gaya belajar student di atas."
        db.close()
    except Exception as e:
        logger.warning(f"Failed to fetch user context for RAG: {e}")

    # Call Groq LLM with the context
    llm = ChatGroq(
        model=config.groq_model_name,
        api_key=config.groq_api_key,
        temperature=0.4,
    )

    system_prompt = (
        "Kamu adalah RAG Tutor yang menjawab pertanyaan HANYA berdasarkan "
        "konteks dokumen yang diberikan. Jangan mengarang informasi. "
        "Sertakan source citation. Respond dalam bahasa Indonesia."
    )
    if user_context:
        system_prompt += user_context

    messages = [SystemMessage(content=system_prompt)]
    
    if session_history:
        messages.append(HumanMessage(content=f"Previous conversation context:\n{session_history}\n\n"))

    messages.append(HumanMessage(content=formatted_prompt))

    response = llm.invoke(messages)
    return response.content
