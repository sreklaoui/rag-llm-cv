"""
Ingestion Package for RAG Pipeline

This package contains modular components for the RAG pipeline:
- embeddings: Embedding model management
- document_loader: PDF loading and parsing
- document_splitter: Semantic chunking and section detection
- vector_store: ChromaDB vector store operations
- rag_pipeline: Main orchestrator
"""

from src.ingestion.embeddings import EmbeddingsManager
from src.ingestion.document_loader import CVDocumentLoader
from src.ingestion.document_splitter import SemanticDocumentSplitter
from src.ingestion.vector_store import VectorStoreManager
from src.ingestion.rag_pipeline import CVRAGPipeline

__all__ = [
    'EmbeddingsManager',
    'CVDocumentLoader',
    'SemanticDocumentSplitter',
    'VectorStoreManager',
    'CVRAGPipeline'
]
