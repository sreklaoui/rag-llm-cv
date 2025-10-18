"""
RAG Pipeline - Main Orchestrator
Coordinates document loading, splitting, embedding, and vector store operations
"""

from pathlib import Path
from typing import List, Optional
from langchain.schema import Document
from dotenv import load_dotenv

# Import centralized config
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from src.config.settings import CV_DIR, RETRIEVAL_K

# Import modular components
from src.ingestion.embeddings import EmbeddingsManager
from src.ingestion.document_loader import CVDocumentLoader
from src.ingestion.document_splitter import SemanticDocumentSplitter
from src.ingestion.vector_store import VectorStoreManager

# Load environment variables
load_dotenv()


class CVRAGPipeline:
    """
    Main RAG Pipeline Orchestrator
    
    Coordinates all components of the RAG pipeline:
    - Document loading (CVDocumentLoader)
    - Semantic splitting (SemanticDocumentSplitter)
    - Embedding generation (EmbeddingsManager)
    - Vector store management (VectorStoreManager)
    """
    
    def __init__(self, cv_directory: Path = CV_DIR):
        """
        Initialize the RAG pipeline with all components
        
        Args:
            cv_directory: Path to directory containing CV PDFs
        """
        self.cv_directory = cv_directory
        self.documents = []
        
        print("=" * 60)
        print("Initializing RAG Pipeline")
        print("=" * 60)
        
        # Initialize components
        self.embeddings_manager = EmbeddingsManager()
        self.document_loader = CVDocumentLoader(cv_directory)
        self.document_splitter = SemanticDocumentSplitter()
        self.vector_store_manager = VectorStoreManager()
        
        # Initialize embeddings
        self.embeddings = self.embeddings_manager.initialize()
        self.vectorstore = None
    
    # Backward compatibility methods
    def _extract_candidate_name(self, text: str) -> str:
        """
        Extract candidate name from CV text
        (Delegates to CVDocumentLoader for backward compatibility)
        
        Args:
            text: Full text of the CV
            
        Returns:
            str: Extracted candidate name
        """
        return self.document_loader.extract_candidate_name(text)
    
    def load_cvs(self) -> List[Document]:
        """
        Load all PDF CVs from the directory
        
        Returns:
            List[Document]: List of loaded documents with metadata
        """
        self.documents = self.document_loader.load_documents()
        return self.documents
    
    def split_documents(
        self,
        documents: List[Document],
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ) -> List[Document]:
        """
        Split documents into semantic chunks
        
        Args:
            documents: Documents to split
            chunk_size: Optional custom chunk size
            chunk_overlap: Optional custom chunk overlap
            
        Returns:
            List[Document]: Chunked documents with metadata
        """
        # Create custom splitter if parameters provided
        if chunk_size or chunk_overlap:
            from src.config.settings import CHUNK_SIZE, CHUNK_OVERLAP
            splitter = SemanticDocumentSplitter(
                chunk_size=chunk_size or CHUNK_SIZE,
                chunk_overlap=chunk_overlap or CHUNK_OVERLAP
            )
            return splitter.split_documents(documents)
        
        return self.document_splitter.split_documents(documents)
    
    def create_vectorstore(self, documents: List[Document]):
        """
        Create ChromaDB vector store from documents
        
        Args:
            documents: Documents to add to vector store
            
        Returns:
            Chroma: Vector store instance
        """
        self.vectorstore = self.vector_store_manager.create_collection(
            documents=documents,
            embeddings=self.embeddings,
            reset=True
        )
        return self.vectorstore
    
    def search(self, query: str, k: int = None) -> List[Document]:
        """
        Search for relevant documents
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List[Document]: Relevant documents
        """
        if not self.vectorstore:
            raise ValueError("Vector store not initialized. Run create_vectorstore first.")
        
        k = k or RETRIEVAL_K
        return self.vector_store_manager.search(query, k=k)
    
    def process_pipeline(self):
        """
        Run the complete RAG pipeline
        
        Returns:
            Chroma: Initialized vector store
        """
        print("\n" + "=" * 60)
        print("Starting RAG Pipeline Processing")
        print("=" * 60)
        
        # Step 1: Load CVs
        documents = self.load_cvs()
        
        # Step 2: Split documents
        splits = self.split_documents(documents)
        
        # Step 3: Create vector store
        self.create_vectorstore(splits)
        
        print("\n" + "=" * 60)
        print("RAG Pipeline completed successfully!")
        print("=" * 60)
        
        return self.vectorstore


def main():
    """Main function to run the RAG pipeline"""
    
    # Check if CVs exist
    if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
        print(f"Error: No CVs found in {CV_DIR}")
        print("Please run generate_cvs.py first to create the CV dataset")
        return
    
    # Initialize and run pipeline
    pipeline = CVRAGPipeline()
    
    try:
        pipeline.process_pipeline()
        
        # Test search
        print("\n" + "=" * 60)
        print("Testing search functionality...")
        print("=" * 60)
        
        test_queries = [
            "Who has experience with Python?",
            "Which candidates graduated from UPC?",
            "Find candidates with machine learning experience"
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            results = pipeline.search(query, k=2)
            print(f"Found {len(results)} results:")
            for i, doc in enumerate(results, 1):
                candidate = doc.metadata.get('candidate_name', 'Unknown')
                section = doc.metadata.get('section_type', 'general')
                print(f"  {i}. {candidate} ({section}) - {doc.page_content[:80]}...")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
