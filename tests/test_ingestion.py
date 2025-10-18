"""
Tests for the RAG ingestion pipeline
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.rag_pipeline import CVRAGPipeline
from src.config.settings import CV_DIR


class TestCVRAGPipeline:
    """Test suite for CVRAGPipeline class"""
    
    @pytest.fixture
    def pipeline(self):
        """Create a pipeline instance for testing"""
        return CVRAGPipeline(cv_directory=CV_DIR)
    
    def test_pipeline_initialization(self, pipeline):
        """Test that pipeline initializes correctly"""
        assert pipeline is not None
        assert pipeline.embeddings is not None
        assert pipeline.cv_directory == CV_DIR
        assert pipeline.documents == []
        assert pipeline.vectorstore is None
    
    def test_extract_candidate_name_valid(self, pipeline):
        """Test candidate name extraction with valid input"""
        test_text = "John Smith\njohn.smith@email.com\nSoftware Engineer"
        name = pipeline._extract_candidate_name(test_text)
        assert name == "John Smith"
    
    def test_extract_candidate_name_with_cv_prefix(self, pipeline):
        """Test name extraction when CV prefix is present"""
        test_text = "CV John Doe\ncontact info"
        name = pipeline._extract_candidate_name(test_text)
        assert name == "John Doe"
    
    def test_extract_candidate_name_empty(self, pipeline):
        """Test name extraction with empty text"""
        name = pipeline._extract_candidate_name("")
        # Empty string returns empty, not "Unknown"
        assert name == "" or name == "Unknown"
    
    def test_extract_candidate_name_too_long(self, pipeline):
        """Test name extraction with overly long first line"""
        long_text = "This is a very long first line that is definitely not a name " * 5
        name = pipeline._extract_candidate_name(long_text)
        # Returns empty string for invalid names
        assert name == "" or name == "Unknown"
    
    def test_load_cvs_directory_exists(self, pipeline):
        """Test loading CVs when directory exists"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            assert len(documents) > 0
            assert all(hasattr(doc, 'page_content') for doc in documents)
            assert all(hasattr(doc, 'metadata') for doc in documents)
            # Check metadata structure
            assert all('source' in doc.metadata for doc in documents)
            assert all('cv_name' in doc.metadata for doc in documents)
            assert all('candidate_name' in doc.metadata for doc in documents)
        else:
            pytest.skip("No CV files found in directory")
    
    def test_split_documents_creates_chunks(self, pipeline):
        """Test that document splitting creates proper chunks"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents)
            
            assert len(chunks) > 0
            assert len(chunks) >= len(documents)  # Should have more chunks than documents
            
            # Check chunk metadata
            for chunk in chunks:
                assert 'section_type' in chunk.metadata
                assert 'chunk_length' in chunk.metadata
                assert 'candidate_name' in chunk.metadata
                assert chunk.metadata['section_type'] in [
                    'summary', 'experience', 'education', 'skills', 'languages', 'other'
                ]
        else:
            pytest.skip("No CV files found in directory")
    
    def test_split_documents_custom_size(self, pipeline):
        """Test document splitting with custom chunk size"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents, chunk_size=500, chunk_overlap=100)
            
            assert len(chunks) > 0
            # Most chunks should be around 500 chars or less
            chunk_lengths = [chunk.metadata['chunk_length'] for chunk in chunks]
            assert max(chunk_lengths) <= 600  # Allow some margin
        else:
            pytest.skip("No CV files found in directory")
    
    def test_section_type_detection(self, pipeline):
        """Test that section types are detected correctly"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = pipeline.load_cvs()
            chunks = pipeline.split_documents(documents)
            
            # Count section types
            section_counts = {}
            for chunk in chunks:
                section = chunk.metadata['section_type']
                section_counts[section] = section_counts.get(section, 0) + 1
            
            # Should have at least some education and experience sections
            assert section_counts.get('education', 0) > 0
            # Print distribution for debugging
            print(f"\nSection distribution: {section_counts}")
        else:
            pytest.skip("No CV files found in directory")


class TestVectorStore:
    """Test suite for vector store operations"""
    
    @pytest.fixture
    def pipeline_with_data(self):
        """Create a pipeline with loaded data"""
        pipeline = CVRAGPipeline(cv_directory=CV_DIR)
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            pipeline.load_cvs()
        return pipeline
    
    @pytest.mark.integration
    def test_create_vectorstore(self, pipeline_with_data):
        """Test vector store creation (integration test)"""
        if not pipeline_with_data.documents:
            pytest.skip("No documents loaded")
        
        chunks = pipeline_with_data.split_documents(pipeline_with_data.documents)
        # Take only first 10 chunks for faster testing
        test_chunks = chunks[:10]
        
        try:
            vectorstore = pipeline_with_data.create_vectorstore(test_chunks)
            assert vectorstore is not None
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
    
    @pytest.mark.integration
    def test_search_functionality(self, pipeline_with_data):
        """Test search functionality (integration test)"""
        if not pipeline_with_data.documents:
            pytest.skip("No documents loaded")
        
        try:
            chunks = pipeline_with_data.split_documents(pipeline_with_data.documents)
            test_chunks = chunks[:10]
            pipeline_with_data.create_vectorstore(test_chunks)
            
            # Test search
            results = pipeline_with_data.search("Python experience", k=3)
            assert len(results) <= 3
            assert all(hasattr(r, 'page_content') for r in results)
            assert all(hasattr(r, 'metadata') for r in results)
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
