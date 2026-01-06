"""
Storage Service - Manages distributed storage and data persistence
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import boto3
import json
import hashlib
from typing import Dict, List, Optional
import logging
from datetime import datetime
import threading
from collections import defaultdict

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DistributedStorage:
    def __init__(self):
        self.local_cache = {}
        self.s3_client = None
        self.dynamodb_client = None
        self.lock = threading.Lock()
        self._initialize_aws_clients()
        
    def _initialize_aws_clients(self):
        """Initialize AWS clients if credentials are available"""
        try:
            self.s3_client = boto3.client('s3')
            self.dynamodb_client = boto3.client('dynamodb')
            logger.info("AWS clients initialized")
        except Exception as e:
            logger.warning(f"AWS clients not available: {str(e)}")
    
    def store_document(self, doc_id: str, content: str, metadata: Dict = None) -> bool:
        """Store document in distributed storage"""
        try:
            doc_data = {
                'id': doc_id,
                'content': content,
                'metadata': metadata or {},
                'timestamp': datetime.now().isoformat()
            }
            
            # Store in local cache
            with self.lock:
                self.local_cache[doc_id] = doc_data
            
            # Persist to S3
            if self.s3_client:
                self._store_to_s3(doc_id, doc_data)
            
            # Store in DynamoDB for fast lookups
            if self.dynamodb_client:
                self._store_to_dynamodb(doc_id, doc_data)
            
            return True
        except Exception as e:
            logger.error(f"Error storing document {doc_id}: {str(e)}")
            return False
    
    def _store_to_s3(self, doc_id: str, doc_data: Dict):
        """Store document to S3"""
        try:
            bucket_name = 'search-engine-storage'
            key = f"documents/{doc_id}.json"
            
            self.s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=json.dumps(doc_data),
                ContentType='application/json'
            )
        except Exception as e:
            logger.warning(f"Failed to store to S3: {str(e)}")
    
    def _store_to_dynamodb(self, doc_id: str, doc_data: Dict):
        """Store document to DynamoDB"""
        try:
            table_name = 'search-engine-documents'
            
            self.dynamodb_client.put_item(
                TableName=table_name,
                Item={
                    'id': {'S': doc_id},
                    'content': {'S': doc_data['content']},
                    'metadata': {'S': json.dumps(doc_data['metadata'])},
                    'timestamp': {'S': doc_data['timestamp']}
                }
            )
        except Exception as e:
            logger.warning(f"Failed to store to DynamoDB: {str(e)}")
    
    def search(self, query: str, limit: int = 100) -> List[Dict]:
        """Search for documents matching query"""
        query_lower = query.lower()
        results = []
        
        with self.lock:
            for doc_id, doc_data in self.local_cache.items():
                content = doc_data.get('content', '').lower()
                metadata_str = json.dumps(doc_data.get('metadata', {})).lower()
                
                # Simple text matching
                if query_lower in content or query_lower in metadata_str:
                    results.append({
                        'id': doc_id,
                        'content': doc_data.get('content', ''),
                        'metadata': doc_data.get('metadata', {})
                    })
                    
                    if len(results) >= limit:
                        break
        
        return results
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Retrieve a specific document"""
        with self.lock:
            if doc_id in self.local_cache:
                return self.local_cache[doc_id]
        
        # Try to load from S3
        if self.s3_client:
            try:
                return self._load_from_s3(doc_id)
            except:
                pass
        
        return None
    
    def _load_from_s3(self, doc_id: str) -> Optional[Dict]:
        """Load document from S3"""
        try:
            bucket_name = 'search-engine-storage'
            key = f"documents/{doc_id}.json"
            
            response = self.s3_client.get_object(Bucket=bucket_name, Key=key)
            content = response['Body'].read().decode('utf-8')
            return json.loads(content)
        except:
            return None

storage = DistributedStorage()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'storage'})

@app.route('/store', methods=['POST'])
def store_document():
    data = request.json
    doc_id = data.get('id')
    content = data.get('content')
    metadata = data.get('metadata', {})
    
    if not doc_id or not content:
        return jsonify({'error': 'Missing required fields'}), 400
    
    success = storage.store_document(doc_id, content, metadata)
    if success:
        return jsonify({'status': 'success', 'doc_id': doc_id})
    else:
        return jsonify({'error': 'Failed to store document'}), 500

@app.route('/search', methods=['POST'])
def search():
    data = request.json
    query = data.get('query', '')
    limit = data.get('limit', 100)
    
    if not query:
        return jsonify({'error': 'Query required'}), 400
    
    results = storage.search(query, limit)
    return jsonify({
        'status': 'success',
        'results': results,
        'count': len(results)
    })

@app.route('/document/<doc_id>', methods=['GET'])
def get_document(doc_id):
    doc = storage.get_document(doc_id)
    if doc:
        return jsonify({'status': 'success', 'document': doc})
    else:
        return jsonify({'error': 'Document not found'}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=False)

