"""
Tests for the Document Loader
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.document_loader import CVDocumentLoader
from src.config.settings import CV_DIR


class TestCVDocumentLoader:
    """Test suite for CVDocumentLoader class"""
    
    @pytest.fixture
    def loader(self):
        """Create a document loader instance"""
        return CVDocumentLoader(CV_DIR)
    
    def test_initialization(self, loader):
        """Test that loader initializes correctly"""
        assert loader is not None
        assert loader.cv_directory == CV_DIR
    
    def test_extract_candidate_name_valid(self, loader):
        """Test candidate name extraction with valid input"""
        test_text = "John Smith\njohn.smith@email.com\nSoftware Engineer"
        name = loader.extract_candidate_name(test_text)
        assert name == "John Smith"
    
    def test_extract_candidate_name_with_cv_prefix(self, loader):
        """Test name extraction when CV prefix is present"""
        test_text = "CV John Doe\ncontact info"
        name = loader.extract_candidate_name(test_text)
        assert name == "John Doe"
    
    def test_extract_candidate_name_with_resume_prefix(self, loader):
        """Test name extraction when Resume prefix is present"""
        test_text = "Resume Jane Smith\ncontact info"
        name = loader.extract_candidate_name(test_text)
        assert name == "Jane Smith"
    
    def test_extract_candidate_name_empty(self, loader):
        """Test name extraction with empty text"""
        name = loader.extract_candidate_name("")
        assert name == ""
    
    def test_extract_candidate_name_too_long(self, loader):
        """Test name extraction with overly long first line"""
        long_text = "This is a very long first line that is definitely not a name " * 5
        name = loader.extract_candidate_name(long_text)
        assert name == ""
    
    def test_extract_candidate_name_too_many_words(self, loader):
        """Test name extraction with too many words"""
        text = "One Two Three Four Five Six Seven"
        name = loader.extract_candidate_name(text)
        assert name == ""  # More than 4 words
    
    def test_load_documents_directory_exists(self, loader):
        """Test loading documents when directory exists"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = loader.load_documents()
            
            assert len(documents) > 0
            assert all(hasattr(doc, 'page_content') for doc in documents)
            assert all(hasattr(doc, 'metadata') for doc in documents)
            
            # Check metadata structure
            for doc in documents:
                assert 'source' in doc.metadata
                assert 'cv_name' in doc.metadata
                assert 'candidate_name' in doc.metadata
                assert isinstance(doc.metadata['candidate_name'], str)
        else:
            pytest.skip("No CV files found in directory")
    
    def test_load_documents_no_directory(self):
        """Test loading documents when directory doesn't exist"""
        fake_dir = Path("/fake/nonexistent/directory")
        loader = CVDocumentLoader(fake_dir)
        
        with pytest.raises(ValueError, match="No PDF files found"):
            loader.load_documents()
    
    def test_candidate_names_extracted(self, loader):
        """Test that candidate names are properly extracted"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = loader.load_documents()
            
            # At least some documents should have non-empty candidate names
            candidate_names = [doc.metadata['candidate_name'] for doc in documents]
            non_empty_names = [name for name in candidate_names if name]
            
            assert len(non_empty_names) > 0
            print(f"\nExtracted {len(non_empty_names)} candidate names")
        else:
            pytest.skip("No CV files found in directory")
    
    def test_metadata_consistency(self, loader):
        """Test that metadata is consistent across pages of same CV"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            documents = loader.load_documents()
            
            # Group by cv_name
            cv_groups = {}
            for doc in documents:
                cv_name = doc.metadata['cv_name']
                if cv_name not in cv_groups:
                    cv_groups[cv_name] = []
                cv_groups[cv_name].append(doc)
            
            # Check that all pages of same CV have same candidate_name
            for cv_name, pages in cv_groups.items():
                if len(pages) > 1:
                    candidate_names = [p.metadata['candidate_name'] for p in pages]
                    assert len(set(candidate_names)) == 1, f"Inconsistent names for {cv_name}"
        else:
            pytest.skip("No CV files found in directory")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
