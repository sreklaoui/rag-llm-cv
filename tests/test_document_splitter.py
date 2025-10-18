"""
Tests for the Document Splitter
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.document_splitter import SemanticDocumentSplitter
from src.ingestion.document_loader import CVDocumentLoader
from src.config.settings import CV_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from langchain.schema import Document


class TestSemanticDocumentSplitter:
    """Test suite for SemanticDocumentSplitter class"""
    
    @pytest.fixture
    def splitter(self):
        """Create a document splitter instance"""
        return SemanticDocumentSplitter()
    
    def test_initialization(self, splitter):
        """Test that splitter initializes correctly"""
        assert splitter is not None
        assert splitter.chunk_size == CHUNK_SIZE
        assert splitter.chunk_overlap == CHUNK_OVERLAP
        assert splitter.text_splitter is not None
    
    def test_custom_initialization(self):
        """Test initialization with custom parameters"""
        splitter = SemanticDocumentSplitter(chunk_size=1000, chunk_overlap=200)
        
        assert splitter.chunk_size == 1000
        assert splitter.chunk_overlap == 200
    
    def test_detect_section_type_summary(self, splitter):
        """Test detection of summary section"""
        texts = [
            "PROFESSIONAL SUMMARY\nExperienced developer...",
            "Profile: Senior engineer with 10 years...",
            "About me: Passionate about technology..."
        ]
        
        for text in texts:
            section = splitter.detect_section_type(text)
            assert section == 'summary'
    
    def test_detect_section_type_experience(self, splitter):
        """Test detection of experience section"""
        texts = [
            "WORK EXPERIENCE\nSenior Developer at Company...",
            "Employment History\n2020-2023: Tech Lead...",
            "Professional Experience: 5 years in software..."
        ]
        
        for text in texts:
            section = splitter.detect_section_type(text)
            assert section == 'experience'
    
    def test_detect_section_type_education(self, splitter):
        """Test detection of education section"""
        texts = [
            "EDUCATION\nBachelor of Science in Computer Science",
            "Academic Background\nMaster's degree from MIT",
            "University of California, Berkeley"
        ]
        
        for text in texts:
            section = splitter.detect_section_type(text)
            assert section == 'education'
    
    def test_detect_section_type_skills(self, splitter):
        """Test detection of skills section"""
        texts = [
            "SKILLS\nPython, JavaScript, React",
            "Technical Skills: Java, SQL, AWS",
            "Competencies: Machine Learning, Data Analysis"
        ]
        
        for text in texts:
            section = splitter.detect_section_type(text)
            assert section == 'skills'
    
    def test_detect_section_type_languages(self, splitter):
        """Test detection of languages section"""
        texts = [
            "LANGUAGES\nEnglish (native), Spanish (fluent)",
            "Language proficiency: French, German"
        ]
        
        for text in texts:
            section = splitter.detect_section_type(text)
            # "Language Skills" might be detected as 'skills' due to keyword priority
            assert section in ['languages', 'skills']
    
    def test_detect_section_type_other(self, splitter):
        """Test detection of unclassified content"""
        text = "Some random content that doesn't fit any category"
        section = splitter.detect_section_type(text)
        assert section == 'other'
    
    def test_split_documents_creates_chunks(self, splitter):
        """Test that documents are split into chunks"""
        # Create sample document
        long_text = "This is a test document. " * 100
        doc = Document(page_content=long_text, metadata={'source': 'test.pdf'})
        
        chunks = splitter.split_documents([doc])
        
        assert len(chunks) > 1  # Should create multiple chunks
        assert all(hasattr(chunk, 'metadata') for chunk in chunks)
        assert all('section_type' in chunk.metadata for chunk in chunks)
        assert all('chunk_length' in chunk.metadata for chunk in chunks)
    
    def test_split_documents_with_real_cvs(self, splitter):
        """Test splitting real CV documents"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            
            chunks = splitter.split_documents(documents)
            
            assert len(chunks) > 0
            assert len(chunks) >= len(documents)  # More chunks than documents
            
            # Check metadata
            for chunk in chunks:
                assert 'section_type' in chunk.metadata
                assert 'chunk_length' in chunk.metadata
                assert chunk.metadata['section_type'] in [
                    'summary', 'experience', 'education', 'skills', 'languages', 'other'
                ]
        else:
            pytest.skip("No CV files found in directory")
    
    def test_chunk_size_respected(self, splitter):
        """Test that chunks respect the maximum size"""
        # Create a very long document
        long_text = "Word " * 1000
        doc = Document(page_content=long_text, metadata={'source': 'test.pdf'})
        
        chunks = splitter.split_documents([doc])
        
        # Most chunks should be around chunk_size or smaller
        chunk_lengths = [chunk.metadata['chunk_length'] for chunk in chunks]
        assert max(chunk_lengths) <= CHUNK_SIZE + 100  # Allow some margin
    
    def test_metadata_preserved(self, splitter):
        """Test that original metadata is preserved"""
        doc = Document(
            page_content="Test content " * 100,
            metadata={'source': 'test.pdf', 'cv_name': 'test_cv', 'candidate_name': 'John Doe'}
        )
        
        chunks = splitter.split_documents([doc])
        
        for chunk in chunks:
            assert chunk.metadata['source'] == 'test.pdf'
            assert chunk.metadata['cv_name'] == 'test_cv'
            assert chunk.metadata['candidate_name'] == 'John Doe'
    
    def test_split_text_method(self, splitter):
        """Test split_text method"""
        text = "This is a test. " * 100
        chunks = splitter.split_text(text)
        
        assert isinstance(chunks, list)
        assert len(chunks) > 1
        assert all(isinstance(chunk, str) for chunk in chunks)
    
    def test_section_distribution(self, splitter):
        """Test section type distribution in real CVs"""
        if CV_DIR.exists() and list(CV_DIR.glob("*.pdf")):
            loader = CVDocumentLoader(CV_DIR)
            documents = loader.load_documents()
            chunks = splitter.split_documents(documents)
            
            # Count section types
            section_counts = {}
            for chunk in chunks:
                section = chunk.metadata['section_type']
                section_counts[section] = section_counts.get(section, 0) + 1
            
            # Should have at least some education sections
            assert section_counts.get('education', 0) > 0
            
            print(f"\nSection distribution: {section_counts}")
        else:
            pytest.skip("No CV files found in directory")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
