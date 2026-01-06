FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    nlohmann-json3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY CMakeLists.txt .
COPY rank_service.cpp .
COPY simple_server.cpp .

RUN mkdir build && cd build && cmake .. && make && cp ranking_service .. && cd .. && rm -rf build

EXPOSE 5003

CMD ["./ranking_service"]

