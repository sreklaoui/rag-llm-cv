"""
Tests for the Embeddings Manager
"""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ingestion.embeddings import EmbeddingsManager
from src.config.settings import EMBEDDING_MODEL, EMBEDDING_DEVICE


class TestEmbeddingsManager:
    """Test suite for EmbeddingsManager class"""
    
    @pytest.fixture
    def embeddings_manager(self):
        """Create an embeddings manager instance"""
        return EmbeddingsManager()
    
    def test_initialization(self, embeddings_manager):
        """Test that embeddings manager initializes correctly"""
        assert embeddings_manager is not None
        assert embeddings_manager.model_name == EMBEDDING_MODEL
        assert embeddings_manager.device == EMBEDDING_DEVICE
        assert embeddings_manager.embeddings is None  # Not initialized yet
    
    def test_initialize_embeddings(self, embeddings_manager):
        """Test embeddings initialization"""
        embeddings = embeddings_manager.initialize()
        
        assert embeddings is not None
        assert embeddings_manager.embeddings is not None
        assert embeddings == embeddings_manager.embeddings
    
    def test_get_embeddings(self, embeddings_manager):
        """Test get_embeddings method"""
        # Should initialize if not already done
        embeddings = embeddings_manager.get_embeddings()
        
        assert embeddings is not None
        assert embeddings_manager.embeddings is not None
    
    def test_embed_text(self, embeddings_manager):
        """Test embedding a single text"""
        text = "This is a test sentence for embedding"
        vector = embeddings_manager.embed_text(text)
        
        assert vector is not None
        assert isinstance(vector, list)
        assert len(vector) == 768  # GTE-Base dimensions
        assert all(isinstance(x, float) for x in vector)
    
    def test_embed_documents(self, embeddings_manager):
        """Test embedding multiple documents"""
        texts = [
            "First document about Python programming",
            "Second document about machine learning",
            "Third document about data science"
        ]
        
        vectors = embeddings_manager.embed_documents(texts)
        
        assert vectors is not None
        assert isinstance(vectors, list)
        assert len(vectors) == 3
        assert all(len(v) == 768 for v in vectors)
    
    def test_custom_model_initialization(self):
        """Test initialization with custom model"""
        custom_manager = EmbeddingsManager(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )
        
        assert custom_manager.model_name == "sentence-transformers/all-MiniLM-L6-v2"
        assert custom_manager.device == "cpu"
    
    def test_embeddings_are_normalized(self, embeddings_manager):
        """Test that embeddings are normalized"""
        text = "Test normalization"
        vector = embeddings_manager.embed_text(text)
        
        # Calculate L2 norm
        import math
        norm = math.sqrt(sum(x**2 for x in vector))
        
        # Should be close to 1.0 (normalized)
        assert abs(norm - 1.0) < 0.01
    
    def test_same_text_same_embedding(self, embeddings_manager):
        """Test that same text produces same embedding"""
        text = "Consistent embedding test"
        
        vector1 = embeddings_manager.embed_text(text)
        vector2 = embeddings_manager.embed_text(text)
        
        # Vectors should be identical
        assert len(vector1) == len(vector2)
        assert all(abs(v1 - v2) < 1e-6 for v1, v2 in zip(vector1, vector2))


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
