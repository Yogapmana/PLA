"""
Document processor for RAG pipeline.

Handles chunking and preprocessing of documents (PDF, text) for vector storage.
"""

from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentProcessor:
    """
    Processes documents into chunks suitable for embedding and retrieval.

    Uses RecursiveCharacterTextSplitter for intelligent chunking that
    preserves semantic boundaries.
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the document processor.

        Args:
            chunk_size: Maximum size of each text chunk
            chunk_overlap: Overlap between consecutive chunks
        """
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split a list of LangChain Documents into chunks."""
        return self.text_splitter.split_documents(documents)

    def split_text(self, text: str, metadata: dict = None) -> List[Document]:
        """
        Split raw text into Document chunks.

        Args:
            text: Raw text content
            metadata: Optional metadata to attach to each chunk
        """
        doc = Document(page_content=text, metadata=metadata or {})
        return self.split_documents([doc])

    def process_pdf(self, file_path: str) -> List[Document]:
        """
        Load and chunk a PDF file.

        Args:
            file_path: Path to the PDF file

        Returns:
            List of Document chunks
        """
        from langchain_community.document_loaders import PyPDFLoader

        loader = PyPDFLoader(file_path)
        documents = loader.load()
        return self.split_documents(documents)

    def process_text_file(self, file_path: str) -> List[Document]:
        """
        Load and chunk a text file.

        Args:
            file_path: Path to the text file

        Returns:
            List of Document chunks
        """
        from langchain_community.document_loaders import TextLoader

        loader = TextLoader(file_path, encoding="utf-8")
        documents = loader.load()
        return self.split_documents(documents)
