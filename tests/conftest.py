"""
Pytest configuration and shared fixtures
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="session")
def project_root():
    """Provide project root path"""
    return PROJECT_ROOT


@pytest.fixture(scope="session")
def test_data_dir(project_root):
    """Provide test data directory"""
    return project_root / "data" / "generated_cvs"


@pytest.fixture(scope="session")
def chromadb_available():
    """Check if ChromaDB is available"""
    try:
        import chromadb
        from chromadb.config import Settings
        
        client = chromadb.HttpClient(
            host="localhost",
            port=8000,
            settings=Settings(anonymized_telemetry=False)
        )
        client.heartbeat()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def api_available():
    """Check if API is available"""
    try:
        from fastapi.testclient import TestClient
        from src.api.main import app
        
        client = TestClient(app)
        response = client.get("/health")
        return response.status_code == 200
    except Exception:
        return False


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "api: mark test as requiring API"
    )
    config.addinivalue_line(
        "markers", "chromadb: mark test as requiring ChromaDB"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically"""
    for item in items:
        # Add integration marker to integration tests
        if "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Add chromadb marker to tests that use ChromaDB
        if "chromadb" in item.nodeid.lower() or "vectorstore" in item.nodeid.lower():
            item.add_marker(pytest.mark.chromadb)
        
        # Add api marker to API tests
        if "test_api" in item.nodeid:
            item.add_marker(pytest.mark.api)
