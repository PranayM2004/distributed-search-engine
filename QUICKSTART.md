# Quick Start Guide

Get the Distributed Search Engine running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- Python 3.9+ (for examples)
- 4GB+ RAM available

## Step 1: Start Services

```bash
# Start all services
docker-compose up -d

# Check service health
curl http://localhost:5001/health  # Indexer
curl http://localhost:5002/health  # Query
curl http://localhost:5004/health  # Storage
```

## Step 2: Index Documents

```bash
# Using the example script
python examples/index_documents.py

# Or manually via curl
curl -X POST http://localhost:5001/index \
  -H "Content-Type: application/json" \
  -d '{
    "id": "doc1",
    "content": "This is a test document",
    "metadata": {"category": "test"}
  }'
```

## Step 3: Search

```bash
# Using the example script
python examples/search_documents.py

# Or manually via curl
curl -X POST http://localhost:5002/search \
  -H "Content-Type: application/json" \
  -d '{"query": "test document"}'
```

## Step 4: View Statistics

```bash
# Indexer stats
curl http://localhost:5001/stats

# Query stats
curl http://localhost:5002/stats
```

## Running Tests

```bash
# Install test dependencies
pip install pytest requests

# Run all tests
pytest tests/

# Run specific test suite
pytest tests/test_indexer.py
pytest tests/test_query.py
pytest tests/test_performance.py
```

## Stopping Services

```bash
docker-compose down
```

## Next Steps

- Read [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design details
- Read [DEPLOYMENT.md](docs/DEPLOYMENT.md) for Kubernetes deployment
- Check [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines

## Troubleshooting

**Services won't start:**
- Check if ports 5001-5004 are available
- Verify Docker has enough resources allocated
- Check logs: `docker-compose logs`

**Tests failing:**
- Ensure services are running: `docker-compose ps`
- Wait for services to be ready: `sleep 30` after starting
- Check service health endpoints

**Performance issues:**
- Increase Docker memory limit
- Check system resources: `docker stats`
- Review service logs for errors

