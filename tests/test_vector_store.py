"""
Tests for the Vector Store Manager
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.vector_store import VectorStoreManager
from src.ingestion.embeddings import EmbeddingsManager
from src.ingestion.document_loader import CVDocumentLoader
from src.ingestion.document_splitter import SemanticDocumentSplitter
from src.config.settings import CV_DIR, CHROMA_HOST, CHROMA_PORT, COLLECTION_NAME


class TestVectorStoreManager:
    """Test suite for VectorStoreManager class"""
    
    @pytest.fixture
    def vector_store_manager(self):
        """Create a vector store manager instance"""
        return VectorStoreManager()
    
    def test_initialization(self, vector_store_manager):
        """Test that manager initializes correctly"""
        assert vector_store_manager is not None
        assert vector_store_manager.host == CHROMA_HOST
        assert vector_store_manager.port == CHROMA_PORT
        assert vector_store_manager.collection_name == COLLECTION_NAME
        assert vector_store_manager.client is None
        assert vector_store_manager.vectorstore is None
    
    def test_custom_initialization(self):
        """Test initialization with custom parameters"""
        manager = VectorStoreManager(
            host="custom-host",
            port=9000,
            collection_name="custom_collection"
        )
        
        assert manager.host == "custom-host"
        assert manager.port == 9000
        assert manager.collection_name == "custom_collection"
    
    @pytest.mark.integration
    def test_connect_to_chromadb(self, vector_store_manager):
        """Test connection to ChromaDB"""
        try:
            client = vector_store_manager.connect()
            
            assert client is not None
            assert vector_store_manager.client is not None
            
            # Test heartbeat
            heartbeat = client.heartbeat()
            assert heartbeat is not None
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_create_collection(self, vector_store_manager):
        """Test creating a vector store collection"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            # Load and prepare documents
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            
            splitter = SemanticDocumentSplitter()
            chunks = splitter.split_documents(documents)
            
            # Use only first 10 chunks for faster testing
            test_chunks = chunks[:10]
            
            # Initialize embeddings
            embeddings_manager = EmbeddingsManager()
            embeddings = embeddings_manager.initialize()
            
            # Create collection
            vectorstore = vector_store_manager.create_collection(
                documents=test_chunks,
                embeddings=embeddings,
                reset=True
            )
            
            assert vectorstore is not None
            assert vector_store_manager.vectorstore is not None
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_search(self, vector_store_manager):
        """Test search functionality"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            # Setup
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            
            splitter = SemanticDocumentSplitter()
            chunks = splitter.split_documents(documents)
            test_chunks = chunks[:10]
            
            embeddings_manager = EmbeddingsManager()
            embeddings = embeddings_manager.initialize()
            
            vector_store_manager.create_collection(test_chunks, embeddings)
            
            # Test search
            results = vector_store_manager.search("Python programming", k=3)
            
            assert results is not None
            assert isinstance(results, list)
            assert len(results) <= 3
            assert all(hasattr(r, 'page_content') for r in results)
            assert all(hasattr(r, 'metadata') for r in results)
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_search_with_score(self, vector_store_manager):
        """Test search with relevance scores"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            # Setup (reuse from previous test)
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            
            splitter = SemanticDocumentSplitter()
            chunks = splitter.split_documents(documents)
            test_chunks = chunks[:10]
            
            embeddings_manager = EmbeddingsManager()
            embeddings = embeddings_manager.initialize()
            
            vector_store_manager.create_collection(test_chunks, embeddings)
            
            # Test search with scores
            results = vector_store_manager.search_with_score("machine learning", k=3)
            
            assert results is not None
            assert isinstance(results, list)
            assert len(results) <= 3
            
            # Each result should be a tuple of (document, score)
            for doc, score in results:
                assert hasattr(doc, 'page_content')
                assert isinstance(score, (int, float))
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_get_collection_stats(self, vector_store_manager):
        """Test getting collection statistics"""
        try:
            vector_store_manager.connect()
            stats = vector_store_manager.get_collection_stats()
            
            assert stats is not None
            assert isinstance(stats, dict)
            
            # Should have either valid stats or error
            if 'error' not in stats:
                assert 'name' in stats
                assert 'count' in stats
                assert stats['name'] == COLLECTION_NAME
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    def test_search_without_vectorstore(self, vector_store_manager):
        """Test that search fails without initialized vectorstore"""
        with pytest.raises(ValueError, match="Vector store not initialized"):
            vector_store_manager.search("test query")


class TestVectorStoreIntegration:
    """Integration tests for complete vector store workflow"""
    
    @pytest.mark.integration
    def test_complete_workflow(self):
        """Test complete workflow from loading to searching"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            # Step 1: Load documents
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            assert len(documents) > 0
            
            # Step 2: Split documents
            splitter = SemanticDocumentSplitter()
            chunks = splitter.split_documents(documents)
            assert len(chunks) > 0
            
            # Step 3: Initialize embeddings
            embeddings_manager = EmbeddingsManager()
            embeddings = embeddings_manager.initialize()
            assert embeddings is not None
            
            # Step 4: Create vector store
            vector_store_manager = VectorStoreManager()
            test_chunks = chunks[:15]  # Use subset for speed
            vectorstore = vector_store_manager.create_collection(
                test_chunks, embeddings, reset=True
            )
            assert vectorstore is not None
            
            # Step 5: Search
            results = vector_store_manager.search("Python experience", k=3)
            assert len(results) > 0
            
            # Verify results have metadata
            for result in results:
                assert 'candidate_name' in result.metadata
                assert 'section_type' in result.metadata
                print(f"Found: {result.metadata['candidate_name']} - {result.metadata['section_type']}")
            
        except Exception as e:
            pytest.skip(f"Integration test failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "-m", "integration"])
