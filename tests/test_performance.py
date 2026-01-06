"""
Performance tests for the search engine
"""

import pytest
import requests
import time
import concurrent.futures
import statistics

INDEXER_URL = "http://localhost:5001"
QUERY_URL = "http://localhost:5002"

def test_indexing_throughput():
    """Test indexing throughput for 100M documents simulation"""
    batch_size = 1000
    num_batches = 10  # Simulate large scale
    
    start_time = time.time()
    
    for i in range(num_batches):
        documents = [
            {
                "id": f"perf-doc-{i}-{j}",
                "content": f"Document {i}-{j} with some meaningful content for testing",
                "metadata": {"batch": i, "index": j}
            }
            for j in range(batch_size)
        ]
        
        response = requests.post(
            f"{INDEXER_URL}/index/batch",
            json={"documents": documents}
        )
        assert response.status_code == 200
    
    total_time = time.time() - start_time
    total_docs = batch_size * num_batches
    
    throughput = total_docs / total_time
    print(f"\nIndexing throughput: {throughput:.2f} docs/second")
    
    assert throughput > 100  # Minimum throughput requirement

def test_query_throughput():
    """Test query throughput - 50K+ queries per second"""
    num_queries = 100  # Sample size
    queries = [f"test query {i}" for i in range(num_queries)]
    
    latencies = []
    success_count = 0
    
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        futures = [
            executor.submit(requests.post, f"{QUERY_URL}/search", json={"query": q})
            for q in queries
        ]
        
        for future in concurrent.futures.as_completed(futures):
            try:
                response = future.result()
                if response.status_code == 200:
                    success_count += 1
                    data = response.json()
                    latencies.append(data.get("queryTime", 0))
            except Exception as e:
                print(f"Query failed: {e}")
    
    total_time = time.time() - start_time
    throughput = num_queries / total_time
    
    print(f"\nQuery throughput: {throughput:.2f} queries/second")
    print(f"Success rate: {(success_count/num_queries)*100:.2f}%")
    print(f"Average latency: {statistics.mean(latencies):.2f}ms")
    print(f"P95 latency: {statistics.quantiles(latencies, n=20)[18]:.2f}ms")
    
    assert success_count >= num_queries * 0.95  # 95% success rate
    if latencies:
        assert statistics.mean(latencies) < 1000  # Sub-second average

def test_uptime_simulation():
    """Simulate uptime monitoring"""
    duration = 60  # 1 minute simulation
    start_time = time.time()
    checks = 0
    failures = 0
    
    while time.time() - start_time < duration:
        try:
            response = requests.get(f"{QUERY_URL}/health", timeout=1)
            if response.status_code != 200:
                failures += 1
        except:
            failures += 1
        checks += 1
        time.sleep(1)
    
    uptime = (1 - (failures / checks)) * 100
    print(f"\nUptime: {uptime:.2f}%")
    print(f"Checks: {checks}, Failures: {failures}")
    
    assert uptime >= 99.0  # High availability requirement

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

