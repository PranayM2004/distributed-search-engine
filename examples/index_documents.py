#!/usr/bin/env python3
"""
Example script to index documents in the search engine
"""

import requests
import json
import time

INDEXER_URL = "http://localhost:5001"

def index_document(doc_id, content, metadata=None):
    """Index a single document"""
    response = requests.post(
        f"{INDEXER_URL}/index",
        json={
            "id": doc_id,
            "content": content,
            "metadata": metadata or {}
        }
    )
    return response.json()

def batch_index_documents(documents):
    """Index multiple documents at once"""
    response = requests.post(
        f"{INDEXER_URL}/index/batch",
        json={"documents": documents}
    )
    return response.json()

def main():
    # Example: Index a few documents
    print("Indexing sample documents...")
    
    documents = [
        {
            "id": "doc1",
            "content": "Python is a high-level programming language known for its simplicity and readability.",
            "metadata": {"category": "programming", "language": "python"}
        },
        {
            "id": "doc2",
            "content": "Java is an object-oriented programming language used for enterprise applications.",
            "metadata": {"category": "programming", "language": "java"}
        },
        {
            "id": "doc3",
            "content": "C++ is a powerful systems programming language with high performance.",
            "metadata": {"category": "programming", "language": "cpp"}
        },
        {
            "id": "doc4",
            "content": "Kubernetes is an open-source container orchestration platform.",
            "metadata": {"category": "devops", "topic": "kubernetes"}
        },
        {
            "id": "doc5",
            "content": "AWS provides cloud computing services for scalable applications.",
            "metadata": {"category": "cloud", "provider": "aws"}
        }
    ]
    
    result = batch_index_documents(documents)
    print(f"Indexed {result.get('indexed', 0)} documents")
    print(json.dumps(result, indent=2))
    
    # Check stats
    stats_response = requests.get(f"{INDEXER_URL}/stats")
    print("\nIndexer Statistics:")
    print(json.dumps(stats_response.json(), indent=2))

if __name__ == "__main__":
    main()

