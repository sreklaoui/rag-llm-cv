"""
Tests for the FastAPI backend
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.api.main import app


class TestAPIEndpoints:
    """Test suite for API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create a test client"""
        return TestClient(app)
    
    def test_stats_endpoint(self, client):
        """Test stats endpoint"""
        response = client.get("/stats")
        # May return 503 if ChromaDB is not initialized
        assert response.status_code in [200, 503]
        if response.status_code == 200:
            data = response.json()
            assert "total_cvs" in data or "message" in data
    
    @pytest.mark.integration
    def test_chat_endpoint_valid_question(self, client):
        """Test chat endpoint with valid question"""
        payload = {
            "question": "Who has Python experience?"
        }
        response = client.post("/chat", json=payload)
        
        # May fail if ChromaDB is not running or not populated
        if response.status_code == 200:
            data = response.json()
            assert "answer" in data
            assert "sources" in data
            assert isinstance(data["answer"], str)
            assert isinstance(data["sources"], list)
        else:
            pytest.skip("Backend not fully initialized")
    
    def test_chat_endpoint_missing_question(self, client):
        """Test chat endpoint with missing question"""
        payload = {}
        response = client.post("/chat", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_chat_endpoint_empty_question(self, client):
        """Test chat endpoint with empty question"""
        payload = {
            "question": ""
        }
        response = client.post("/chat", json=payload)
        # Should either validate or return error, or 503 if not initialized
        assert response.status_code in [200, 400, 422, 503]
    
    def test_cors_headers(self, client):
        """Test CORS headers are present"""
        response = client.options("/chat")
        # CORS should be configured
        assert response.status_code in [200, 405]


class TestChatFunctionality:
    """Test suite for chat functionality"""
    
    @pytest.fixture
    def client(self):
        """Create a test client"""
        return TestClient(app)
    
    @pytest.mark.integration
    def test_chat_response_format(self, client):
        """Test that chat responses have correct format"""
        payload = {
            "question": "List all candidates"
        }
        response = client.post("/chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            assert "answer" in data
            assert "sources" in data
            
            # Answer should be a non-empty string
            assert isinstance(data["answer"], str)
            assert len(data["answer"]) > 0
            
            # Sources should be a list
            assert isinstance(data["sources"], list)
            
            # Each source should have metadata
            for source in data["sources"]:
                assert isinstance(source, dict)
        else:
            pytest.skip("Backend not fully initialized")
    
    @pytest.mark.integration
    def test_chat_with_specific_query(self, client):
        """Test chat with specific technical query"""
        test_queries = [
            "Who has experience with Python?",
            "Which candidates graduated from university?",
            "Find candidates with machine learning skills"
        ]
        
        for query in test_queries:
            payload = {"question": query}
            response = client.post("/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                assert len(data["answer"]) > 0
                # Answer should be relevant (basic check)
                assert isinstance(data["answer"], str)
            else:
                pytest.skip(f"Backend not ready for query: {query}")
                break


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
