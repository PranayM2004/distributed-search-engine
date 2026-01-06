"""
Distributed Indexer Service
Handles document indexing and distribution across multiple nodes
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import time
import hashlib
import json
import boto3
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List
import logging
from dataclasses import dataclass
from datetime import datetime

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Document:
    id: str
    content: str
    metadata: Dict
    timestamp: datetime

class DistributedIndexer:
    def __init__(self, node_id: str, num_nodes: int = 3):
        self.node_id = node_id
        self.num_nodes = num_nodes
        self.index = {}
        self.node_assignments = {}
        self.s3_client = boto3.client('s3') if self._check_aws_credentials() else None
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.indexed_count = 0
        self.lock = threading.Lock()
        
    def _check_aws_credentials(self) -> bool:
        """Check if AWS credentials are available"""
        try:
            boto3.client('s3').list_buckets()
            return True
        except:
            logger.warning("AWS credentials not configured, using local storage")
            return False
    
    def _get_node_for_document(self, doc_id: str) -> str:
        """Determine which node should handle this document"""
        hash_value = int(hashlib.md5(doc_id.encode()).hexdigest(), 16)
        node_index = hash_value % self.num_nodes
        return f"node-{node_index}"
    
    def index_document(self, doc_id: str, content: str, metadata: Dict = None) -> Dict:
        """Index a single document"""
        try:
            doc = Document(
                id=doc_id,
                content=content,
                metadata=metadata or {},
                timestamp=datetime.now()
            )
            
            # Determine target node
            target_node = self._get_node_for_document(doc_id)
            
            # If this is our node, store locally
            if target_node == self.node_id:
                with self.lock:
                    self.index[doc_id] = {
                        'content': content,
                        'metadata': metadata or {},
                        'timestamp': doc.timestamp.isoformat(),
                        'node': self.node_id
                    }
                    self.indexed_count += 1
                
                # Persist to S3 if available
                if self.s3_client:
                    self._persist_to_s3(doc_id, doc)
                
                logger.info(f"Indexed document {doc_id} on {self.node_id}")
            else:
                # Store reference for distributed lookup
                with self.lock:
                    self.node_assignments[doc_id] = target_node
            
            return {
                'status': 'success',
                'doc_id': doc_id,
                'node': target_node,
                'indexed': target_node == self.node_id
            }
        except Exception as e:
            logger.error(f"Error indexing document {doc_id}: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _persist_to_s3(self, doc_id: str, doc: Document):
        """Persist document to S3"""
        try:
            bucket_name = 'search-engine-index'
            key = f"index/{self.node_id}/{doc_id}.json"
            
            data = {
                'id': doc.id,
                'content': doc.content,
                'metadata': doc.metadata,
                'timestamp': doc.timestamp.isoformat()
            }
            
            self.s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=json.dumps(data),
                ContentType='application/json'
            )
        except Exception as e:
            logger.warning(f"Failed to persist to S3: {str(e)}")
    
    def batch_index(self, documents: List[Dict]) -> Dict:
        """Index multiple documents in parallel"""
        futures = []
        for doc in documents:
            future = self.executor.submit(
                self.index_document,
                doc.get('id'),
                doc.get('content'),
                doc.get('metadata')
            )
            futures.append(future)
        
        results = [f.get() for f in futures]
        return {
            'status': 'success',
            'indexed': len(results),
            'results': results
        }
    
    def get_stats(self) -> Dict:
        """Get indexing statistics"""
        with self.lock:
            return {
                'node_id': self.node_id,
                'documents_indexed': self.indexed_count,
                'total_assignments': len(self.node_assignments),
                'index_size': len(self.index)
            }

# Initialize indexer
indexer = DistributedIndexer(
    node_id=request.headers.get('X-Node-ID', 'node-0'),
    num_nodes=int(request.headers.get('X-Num-Nodes', '3'))
)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'indexer'})

@app.route('/index', methods=['POST'])
def index_document():
    data = request.json
    doc_id = data.get('id')
    content = data.get('content')
    metadata = data.get('metadata', {})
    
    if not doc_id or not content:
        return jsonify({'error': 'Missing required fields: id, content'}), 400
    
    result = indexer.index_document(doc_id, content, metadata)
    return jsonify(result)

@app.route('/index/batch', methods=['POST'])
def batch_index():
    data = request.json
    documents = data.get('documents', [])
    
    if not documents:
        return jsonify({'error': 'No documents provided'}), 400
    
    result = indexer.batch_index(documents)
    return jsonify(result)

@app.route('/stats', methods=['GET'])
def get_stats():
    stats = indexer.get_stats()
    return jsonify(stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)

