cmake_minimum_required(VERSION 3.15)
project(RankingService)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find required packages
find_package(Threads REQUIRED)

# Include directories
include_directories(${CMAKE_CURRENT_SOURCE_DIR})

# Source files - use simple_server for easier compilation
set(SOURCES
    rank_service.cpp
    simple_server.cpp
)

# Executable
add_executable(ranking_service ${SOURCES})

# Link libraries
target_link_libraries(ranking_service 
    PRIVATE 
    Threads::Threads
)

# Compiler flags
target_compile_options(ranking_service PRIVATE
    -Wall -Wextra -O3
)

# Install
install(TARGETS ranking_service DESTINATION bin)

