# Contributing Guidelines

## Development Setup

1. Clone the repository
2. Install dependencies:
   ```bash
   # Python services
   pip install -r services/indexer/requirements.txt
   pip install -r services/storage/requirements.txt
   
   # Java service
   cd services/query && ./gradlew build
   
   # C++ service
   cd services/ranking && mkdir build && cd build && cmake .. && make
   ```

3. Start services with Docker Compose:
   ```bash
   docker-compose up
   ```

## Testing

Run all tests:
```bash
make test
```

Run specific test suites:
```bash
make test-unit
make test-integration
```

## Code Style

- **Python**: Follow PEP 8
- **Java**: Follow Google Java Style Guide
- **C++**: Follow Google C++ Style Guide

## Pull Request Process

1. Create a feature branch
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass
5. Update documentation if needed
6. Submit pull request

## Performance Requirements

- Query latency must be < 1 second
- Indexing throughput should maintain > 100 docs/second
- All services must pass health checks

