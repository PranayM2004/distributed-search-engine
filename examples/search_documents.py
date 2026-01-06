#!/usr/bin/env python3
"""
Example script to search documents in the search engine
"""

import requests
import json
import time

QUERY_URL = "http://localhost:5002"

def search(query):
    """Perform a search query"""
    start_time = time.time()
    response = requests.post(
        f"{QUERY_URL}/search",
        json={"query": query}
    )
    elapsed = (time.time() - start_time) * 1000  # Convert to milliseconds
    
    if response.status_code == 200:
        data = response.json()
        data['actual_time_ms'] = elapsed
        return data
    else:
        return {"error": response.text}

def main():
    queries = [
        "programming language",
        "cloud computing",
        "container orchestration",
        "high performance",
        "enterprise applications"
    ]
    
    print("Performing search queries...\n")
    
    for query in queries:
        print(f"Query: '{query}'")
        result = search(query)
        
        if "error" not in result:
            print(f"  Results: {result.get('totalResults', 0)}")
            print(f"  Query time: {result.get('queryTime', 0)}ms (actual: {result.get('actual_time_ms', 0):.2f}ms)")
            
            # Show top 3 results
            results = result.get('results', [])[:3]
            for i, ranked_result in enumerate(results, 1):
                if isinstance(ranked_result, dict):
                    result_data = ranked_result.get('result', ranked_result)
                    score = ranked_result.get('score', 0)
                    print(f"    {i}. Score: {score:.3f} - {result_data.get('id', 'unknown')}")
                    print(f"       Content: {result_data.get('content', '')[:80]}...")
        else:
            print(f"  Error: {result['error']}")
        
        print()

if __name__ == "__main__":
    main()

