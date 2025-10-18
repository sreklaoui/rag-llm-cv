"""
Tests for configuration settings
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.config import settings


class TestConfiguration:
    """Test suite for configuration settings"""
    
    def test_project_root_exists(self):
        """Test that project root is defined and exists"""
        assert settings.PROJECT_ROOT is not None
        assert settings.PROJECT_ROOT.exists()
        assert settings.PROJECT_ROOT.is_dir()
    
    def test_data_directories_defined(self):
        """Test that data directories are defined"""
        assert settings.DATA_DIR is not None
        assert settings.CV_DIR is not None
        assert settings.CHROMA_PERSIST_DIR is not None
    
    def test_model_settings_defined(self):
        """Test that model settings are defined"""
        assert settings.EMBEDDING_MODEL is not None
        assert settings.OPENAI_MODEL is not None
        assert settings.EMBEDDING_DEVICE is not None
        
        # Check values
        assert settings.EMBEDDING_MODEL == "thenlper/gte-base"
        assert settings.OPENAI_MODEL == "gpt-3.5-turbo"
        assert settings.EMBEDDING_DEVICE in ["cpu", "cuda", "mps"]
    
    def test_chromadb_settings_defined(self):
        """Test that ChromaDB settings are defined"""
        assert settings.CHROMA_HOST is not None
        assert settings.CHROMA_PORT is not None
        assert settings.COLLECTION_NAME is not None
        
        # Check values
        assert settings.CHROMA_HOST == "localhost"
        assert settings.CHROMA_PORT == 8000
        assert settings.COLLECTION_NAME == "cv_collection"
    
    def test_api_settings_defined(self):
        """Test that API settings are defined"""
        assert settings.API_HOST is not None
        assert settings.API_PORT is not None
        
        # Check values
        assert settings.API_HOST == "0.0.0.0"
        assert settings.API_PORT == 8001
    
    def test_rag_parameters_defined(self):
        """Test that RAG parameters are defined"""
        assert settings.CHUNK_SIZE is not None
        assert settings.CHUNK_OVERLAP is not None
        assert settings.RETRIEVAL_K is not None
        
        # Check values are reasonable
        assert settings.CHUNK_SIZE > 0
        assert settings.CHUNK_OVERLAP >= 0
        assert settings.CHUNK_OVERLAP < settings.CHUNK_SIZE
        assert settings.RETRIEVAL_K > 0
        
        # Check specific values
        assert settings.CHUNK_SIZE == 800
        assert settings.CHUNK_OVERLAP == 150
        assert settings.RETRIEVAL_K == 5
    
    def test_prompt_template_defined(self):
        """Test that prompt template is defined"""
        assert settings.ASSISTANT_PROMPT_TEMPLATE is not None
        assert len(settings.ASSISTANT_PROMPT_TEMPLATE) > 0
        
        # Check that template has required placeholders
        assert "{context}" in settings.ASSISTANT_PROMPT_TEMPLATE
        assert "{question}" in settings.ASSISTANT_PROMPT_TEMPLATE
    
    def test_openai_api_key_handling(self):
        """Test OpenAI API key handling"""
        # Should either be set or None (not raise error)
        api_key = settings.OPENAI_API_KEY
        assert api_key is None or isinstance(api_key, str)


class TestPathConfiguration:
    """Test suite for path configurations"""
    
    def test_cv_directory_path(self):
        """Test CV directory path structure"""
        assert settings.CV_DIR.name == "generated_cvs"
        assert "data" in str(settings.CV_DIR)
    
    def test_chroma_directory_path(self):
        """Test ChromaDB directory path structure"""
        assert settings.CHROMA_PERSIST_DIR.name == "chroma"
        assert "chroma_db" in str(settings.CHROMA_PERSIST_DIR)
        assert "data" in str(settings.CHROMA_PERSIST_DIR)
    
    def test_paths_are_relative_to_project_root(self):
        """Test that paths are relative to project root"""
        assert settings.PROJECT_ROOT in settings.DATA_DIR.parents
        assert settings.PROJECT_ROOT in settings.CV_DIR.parents
        assert settings.PROJECT_ROOT in settings.CHROMA_PERSIST_DIR.parents


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
