"""
Integration tests for Query Service
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:5002"

def test_health_check():
    """Test health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_search_query():
    """Test search functionality"""
    query = {
        "query": "test search"
    }
    
    response = requests.post(f"{BASE_URL}/search", json=query)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "queryTime" in data
    assert data["queryTime"] < 1000  # Sub-second latency

def test_query_latency():
    """Test query latency requirement"""
    query = {"query": "performance test"}
    
    start_time = time.time()
    response = requests.post(f"{BASE_URL}/search", json=query)
    elapsed = (time.time() - start_time) * 1000  # Convert to milliseconds
    
    assert response.status_code == 200
    assert elapsed < 1000  # Must be sub-second

def test_concurrent_queries():
    """Test handling concurrent queries"""
    import concurrent.futures
    
    def make_query(query_text):
        response = requests.post(f"{BASE_URL}/search", json={"query": query_text})
        return response.status_code == 200
    
    queries = [f"concurrent query {i}" for i in range(50)]
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        results = list(executor.map(make_query, queries))
    
    assert all(results)  # All queries should succeed

def test_get_stats():
    """Test query statistics"""
    response = requests.get(f"{BASE_URL}/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_unique_queries" in data

if __name__ == "__main__":
    pytest.main([__file__])

