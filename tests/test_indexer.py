"""
Unit tests for Indexer Service
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:5001"

def test_health_check():
    """Test health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_index_single_document():
    """Test indexing a single document"""
    doc = {
        "id": "test-doc-1",
        "content": "This is a test document for the search engine.",
        "metadata": {"category": "test"}
    }
    
    response = requests.post(f"{BASE_URL}/index", json=doc)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["doc_id"] == "test-doc-1"

def test_batch_index():
    """Test batch indexing"""
    documents = [
        {"id": f"batch-doc-{i}", "content": f"Document {i} content", "metadata": {}}
        for i in range(10)
    ]
    
    response = requests.post(f"{BASE_URL}/index/batch", json={"documents": documents})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["indexed"] == 10

def test_get_stats():
    """Test statistics endpoint"""
    response = requests.get(f"{BASE_URL}/stats")
    assert response.status_code == 200
    data = response.json()
    assert "documents_indexed" in data
    assert "node_id" in data

def test_index_performance():
    """Performance test for indexing"""
    start_time = time.time()
    
    documents = [
        {"id": f"perf-doc-{i}", "content": f"Performance test document {i}", "metadata": {}}
        for i in range(100)
    ]
    
    response = requests.post(f"{BASE_URL}/index/batch", json={"documents": documents})
    elapsed = time.time() - start_time
    
    assert response.status_code == 200
    assert elapsed < 5.0  # Should index 100 docs in under 5 seconds

if __name__ == "__main__":
    pytest.main([__file__])

