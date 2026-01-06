# Ranking Service

C++ service implementing advanced ranking algorithms with NLP and vector embeddings.

## Building

```bash
mkdir build && cd build
cmake ..
make
```

## Dependencies

- C++17 compiler
- CMake 3.15+
- nlohmann/json
- cpprestsdk (for HTTP server)
- pthread

## Running

```bash
./ranking_service
```

The service listens on port 5003.

## API

- POST `/rank` - Rank search results
- GET `/health` - Health check

