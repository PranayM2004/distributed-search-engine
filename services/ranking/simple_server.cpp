/**
 * Simple HTTP server for Ranking Service using raw sockets
 * Alternative lightweight implementation
 */

#include "rank_service.cpp"
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <string>
#include <sstream>
#include <thread>
#include <vector>

class SimpleHTTPServer {
private:
    int port;
    int server_fd;
    RankingServer rankingServer;
    
public:
    SimpleHTTPServer(int port) : port(port), server_fd(-1) {}
    
    void start() {
        struct sockaddr_in address;
        int opt = 1;
        int addrlen = sizeof(address);
        
        // Create socket
        if ((server_fd = socket(AF_INET, SOCK_STREAM, 0)) == 0) {
            perror("socket failed");
            exit(EXIT_FAILURE);
        }
        
        // Set socket options
        if (setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt))) {
            perror("setsockopt");
            exit(EXIT_FAILURE);
        }
        
        address.sin_family = AF_INET;
        address.sin_addr.s_addr = INADDR_ANY;
        address.sin_port = htons(port);
        
        // Bind
        if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) < 0) {
            perror("bind failed");
            exit(EXIT_FAILURE);
        }
        
        // Listen
        if (listen(server_fd, 100) < 0) {
            perror("listen");
            exit(EXIT_FAILURE);
        }
        
        std::cout << "Ranking service listening on port " << port << std::endl;
        
        // Accept connections
        while (true) {
            int new_socket;
            if ((new_socket = accept(server_fd, (struct sockaddr *)&address, (socklen_t*)&addrlen)) < 0) {
                perror("accept");
                continue;
            }
            
            // Handle in separate thread
            std::thread(&SimpleHTTPServer::handleRequest, this, new_socket).detach();
        }
    }
    
    void handleRequest(int socket) {
        char buffer[4096] = {0};
        read(socket, buffer, 4096);
        
        std::string request(buffer);
        std::string response;
        
        if (request.find("GET /health") != std::string::npos) {
            response = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{\"status\":\"healthy\",\"service\":\"ranking\"}";
        } else if (request.find("POST /rank") != std::string::npos) {
            // Extract JSON body
            size_t bodyStart = request.find("\r\n\r\n");
            if (bodyStart != std::string::npos) {
                std::string body = request.substr(bodyStart + 4);
                try {
                    nlohmann::json requestJson = nlohmann::json::parse(body);
                    auto result = rankingServer.handleRankRequest(requestJson);
                    std::string resultStr = result.dump();
                    response = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n" + resultStr;
                } catch (const std::exception& e) {
                    response = "HTTP/1.1 500 Internal Server Error\r\nContent-Type: application/json\r\n\r\n{\"error\":\"" + std::string(e.what()) + "\"}";
                }
            } else {
                response = "HTTP/1.1 400 Bad Request\r\n\r\n";
            }
        } else {
            response = "HTTP/1.1 404 Not Found\r\n\r\n";
        }
        
        send(socket, response.c_str(), response.length(), 0);
        close(socket);
    }
    
    ~SimpleHTTPServer() {
        if (server_fd >= 0) {
            close(server_fd);
        }
    }
};

int main() {
    SimpleHTTPServer server(5003);
    server.start();
    return 0;
}

