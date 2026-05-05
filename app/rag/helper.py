"""
RAG Helper — ChromaDB vector store manager.

Handles document embedding, storage, and similarity search
using local sentence-transformers embeddings (free, no API key needed).
"""

import os
import logging
from typing import List, Optional, Tuple

import chromadb
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from app.config import config
from app.rag.processor import DocumentProcessor

logger = logging.getLogger(__name__)


class RAGHelper:
    """
    Manages the RAG pipeline: document loading, embedding, and retrieval.

    Uses:
    - sentence-transformers/all-MiniLM-L6-v2 for embeddings (free, local)
    - ChromaDB for vector storage and similarity search
    """

    def __init__(
        self,
        collection_name: Optional[str] = None,
        persist_directory: Optional[str] = None,
    ):
        """
        Initialize the RAG helper.

        Args:
            collection_name: ChromaDB collection name
            persist_directory: Directory for persistent vector storage
        """
        self.collection_name = collection_name or config.chroma_collection_name
        self.persist_directory = persist_directory or config.chroma_persist_dir

        # Initialize local embeddings (free, no API key needed)
        self.embeddings = HuggingFaceEmbeddings(
            model_name=config.embedding_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

        self.processor = DocumentProcessor()
        self.vectorstore: Optional[Chroma] = None
        self._initialize_vectorstore()

    def _initialize_vectorstore(self):
        """Initialize or load the ChromaDB vector store."""
        try:
            os.makedirs(self.persist_directory, exist_ok=True)

            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
            )
            logger.info(
                f"ChromaDB initialized: collection='{self.collection_name}', "
                f"dir='{self.persist_directory}'"
            )
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            self.vectorstore = None

    def load_pdf(self, file_path: str) -> bool:
        """
        Load a PDF file into the knowledge base.

        Args:
            file_path: Path to the PDF file

        Returns:
            True if successful
        """
        try:
            chunks = self.processor.process_pdf(file_path)
            if self.vectorstore and chunks:
                self.vectorstore.add_documents(chunks)
                logger.info(f"Loaded PDF: {file_path} ({len(chunks)} chunks)")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading PDF '{file_path}': {e}")
            return False

    def load_text(self, file_path: str) -> bool:
        """
        Load a text file into the knowledge base.

        Args:
            file_path: Path to the text file

        Returns:
            True if successful
        """
        try:
            chunks = self.processor.process_text_file(file_path)
            if self.vectorstore and chunks:
                self.vectorstore.add_documents(chunks)
                logger.info(f"Loaded text: {file_path} ({len(chunks)} chunks)")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading text '{file_path}': {e}")
            return False

    def load_text_content(self, text: str, metadata: dict = None) -> bool:
        """
        Load raw text content directly into the knowledge base.

        Args:
            text: Raw text content
            metadata: Optional metadata

        Returns:
            True if successful
        """
        try:
            chunks = self.processor.split_text(text, metadata)
            if self.vectorstore and chunks:
                self.vectorstore.add_documents(chunks)
                logger.info(f"Loaded text content ({len(chunks)} chunks)")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading text content: {e}")
            return False

    def query(self, question: str, k: int = 4) -> List[str]:
        """
        Query the knowledge base — returns relevant document contents.

        Args:
            question: The search query
            k: Number of documents to retrieve

        Returns:
            List of relevant document content strings
        """
        try:
            if not self.vectorstore:
                return []

            docs = self.vectorstore.similarity_search(question, k=k)
            return [doc.page_content for doc in docs]
        except Exception as e:
            logger.error(f"Error querying knowledge base: {e}")
            return []

    def query_with_scores(
        self, question: str, k: int = 4
    ) -> List[Tuple[str, float]]:
        """
        Query with similarity scores for confidence filtering.

        Args:
            question: The search query
            k: Number of documents to retrieve

        Returns:
            List of (content, score) tuples
        """
        try:
            if not self.vectorstore:
                return []

            results = self.vectorstore.similarity_search_with_score(question, k=k)
            return [(doc.page_content, score) for doc, score in results]
        except Exception as e:
            logger.error(f"Error querying with scores: {e}")
            return []

    def get_document_count(self) -> int:
        """Get the number of document chunks in the knowledge base."""
        try:
            if self.vectorstore:
                collection = self.vectorstore._collection
                return collection.count()
            return 0
        except Exception as e:
            logger.error(f"Error getting document count: {e}")
            return 0

    def clear_database(self) -> bool:
        """Clear all documents from the knowledge base."""
        try:
            if self.vectorstore:
                client = chromadb.PersistentClient(path=self.persist_directory)
                client.delete_collection(name=self.collection_name)
                self._initialize_vectorstore()
                logger.info("Knowledge base cleared")
                return True
            return False
        except Exception as e:
            logger.error(f"Error clearing database: {e}")
            return False
