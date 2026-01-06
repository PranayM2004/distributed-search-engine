"""
Pytest configuration and fixtures
"""

import pytest
import requests
import time

@pytest.fixture(scope="session")
def wait_for_services():
    """Wait for all services to be ready"""
    services = [
        "http://localhost:5001/health",  # Indexer
        "http://localhost:5002/health",  # Query
        "http://localhost:5004/health",  # Storage
    ]
    
    max_retries = 30
    for service_url in services:
        for i in range(max_retries):
            try:
                response = requests.get(service_url, timeout=2)
                if response.status_code == 200:
                    break
            except:
                if i == max_retries - 1:
                    pytest.skip(f"Service {service_url} is not available")
                time.sleep(1)

