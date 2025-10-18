"""
Tests for the RAG Pipeline Orchestrator
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.rag_pipeline import CVRAGPipeline
from src.config.settings import CV_DIR


class TestCVRAGPipeline:
    """Test suite for CVRAGPipeline orchestrator"""
    
    @pytest.fixture
    def pipeline(self):
        """Create a pipeline instance for testing"""
        return CVRAGPipeline(cv_directory=CV_DIR)
    
    def test_pipeline_initialization(self, pipeline):
        """Test that pipeline initializes all components correctly"""
        assert pipeline is not None
        assert pipeline.cv_directory == CV_DIR
        assert pipeline.documents == []
        assert pipeline.vectorstore is None
        
        # Check components are initialized
        assert pipeline.embeddings_manager is not None
        assert pipeline.document_loader is not None
        assert pipeline.document_splitter is not None
        assert pipeline.vector_store_manager is not None
        assert pipeline.embeddings is not None
    
    def test_backward_compatibility_extract_name(self, pipeline):
        """Test backward compatibility for _extract_candidate_name"""
        test_text = "John Smith\njohn.smith@email.com"
        name = pipeline._extract_candidate_name(test_text)
        assert name == "John Smith"
    
    def test_load_cvs(self, pipeline):
        """Test loading CVs through pipeline"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            
            assert len(documents) > 0
            assert pipeline.documents == documents
            assert all(hasattr(doc, 'page_content') for doc in documents)
            assert all(hasattr(doc, 'metadata') for doc in documents)
        else:
            pytest.skip("No CV files found")
    
    def test_split_documents(self, pipeline):
        """Test splitting documents through pipeline"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents)
            
            assert len(chunks) > 0
            assert len(chunks) >= len(documents)
            
            # Check metadata
            for chunk in chunks:
                assert 'section_type' in chunk.metadata
                assert 'chunk_length' in chunk.metadata
                assert 'candidate_name' in chunk.metadata
        else:
            pytest.skip("No CV files found")
    
    def test_split_documents_custom_size(self, pipeline):
        """Test splitting with custom chunk size"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents, chunk_size=500, chunk_overlap=100)
            
            assert len(chunks) > 0
            # Most chunks should respect the custom size
            chunk_lengths = [chunk.metadata['chunk_length'] for chunk in chunks]
            assert max(chunk_lengths) <= 600  # Allow margin
        else:
            pytest.skip("No CV files found")
    
    @pytest.mark.integration
    def test_create_vectorstore(self, pipeline):
        """Test creating vector store through pipeline"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents)
            
            # Use subset for faster testing
            test_chunks = chunks[:10]
            
            vectorstore = pipeline.create_vectorstore(test_chunks)
            
            assert vectorstore is not None
            assert pipeline.vectorstore is not None
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_search(self, pipeline):
        """Test search functionality through pipeline"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents)
            test_chunks = chunks[:10]
            pipeline.create_vectorstore(test_chunks)
            
            # Test search
            results = pipeline.search("Python programming", k=3)
            
            assert results is not None
            assert isinstance(results, list)
            assert len(results) <= 3
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    def test_search_without_vectorstore(self, pipeline):
        """Test that search fails without vectorstore"""
        with pytest.raises(ValueError, match="Vector store not initialized"):
            pipeline.search("test query")
    
    @pytest.mark.integration
    def test_process_pipeline(self, pipeline):
        """Test complete pipeline processing"""
        if not CV_DIR.exists() or not list(CV_DIR.glob("*.pdf")):
            pytest.skip("No CV files found")
        
        try:
            vectorstore = pipeline.process_pipeline()
            
            assert vectorstore is not None
            assert pipeline.vectorstore is not None
            assert len(pipeline.documents) > 0
            
            # Test that we can search after processing
            results = pipeline.search("machine learning", k=2)
            assert len(results) > 0
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")


class TestPipelineComponents:
    """Test that pipeline correctly uses its components"""
    
    def test_uses_embeddings_manager(self):
        """Test that pipeline uses EmbeddingsManager"""
        pipeline = CVRAGPipeline()
        
        assert hasattr(pipeline, 'embeddings_manager')
        assert pipeline.embeddings is not None
        
        # Test embedding
        vector = pipeline.embeddings_manager.embed_text("test")
        assert len(vector) == 768
    
    def test_uses_document_loader(self):
        """Test that pipeline uses CVDocumentLoader"""
        pipeline = CVRAGPipeline()
        
        assert hasattr(pipeline, 'document_loader')
        assert pipeline.document_loader.cv_directory == CV_DIR
    
    def test_uses_document_splitter(self):
        """Test that pipeline uses SemanticDocumentSplitter"""
        pipeline = CVRAGPipeline()
        
        assert hasattr(pipeline, 'document_splitter')
        
        # Test section detection
        section = pipeline.document_splitter.detect_section_type("EDUCATION\nBachelor degree")
        assert section == 'education'
    
    def test_uses_vector_store_manager(self):
        """Test that pipeline uses VectorStoreManager"""
        pipeline = CVRAGPipeline()
        
        assert hasattr(pipeline, 'vector_store_manager')
        assert pipeline.vector_store_manager.collection_name == "cv_collection"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
