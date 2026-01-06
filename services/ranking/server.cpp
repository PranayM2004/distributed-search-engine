/**
 * HTTP Server wrapper for Ranking Service
 */

#include <iostream>
#include <string>
#include "rank_service.cpp"
#include <cpprest/http_listener.h>
#include <cpprest/json.h>

using namespace web;
using namespace web::http;
using namespace web::http::experimental::listener;

RankingServer rankingServer(5003);

void handle_rank_request(http_request request) {
    request.extract_json().then([=](json::value body) {
        try {
            nlohmann::json njson;
            
            // Convert cpprest json to nlohmann json
            std::string bodyStr = utility::conversions::to_utf8string(body.serialize());
            njson = nlohmann::json::parse(bodyStr);
            
            auto result = rankingServer.handleRankRequest(njson);
            std::string resultStr = result.dump();
            
            json::value response = json::value::parse(utility::conversions::to_string_t(resultStr));
            
            request.reply(status_codes::OK, response);
        } catch (const std::exception& e) {
            json::value error;
            error[U("status")] = json::value::string(U("error"));
            error[U("message")] = json::value::string(utility::conversions::to_string_t(e.what()));
            request.reply(status_codes::InternalError, error);
        }
    }).wait();
}

void handle_health(http_request request) {
    json::value response;
    response[U("status")] = json::value::string(U("healthy"));
    response[U("service")] = json::value::string(U("ranking"));
    request.reply(status_codes::OK, response);
}

int main() {
    http_listener listener(U("http://0.0.0.0:5003/"));
    
    listener.support(methods::POST, [](http_request request) {
        auto path = request.relative_uri().path();
        if (path == U("/rank")) {
            handle_rank_request(request);
        } else {
            request.reply(status_codes::NotFound);
        }
    });
    
    listener.support(methods::GET, [](http_request request) {
        auto path = request.relative_uri().path();
        if (path == U("/health")) {
            handle_health(request);
        } else {
            request.reply(status_codes::NotFound);
        }
    });
    
    try {
        listener.open().wait();
        std::cout << "Ranking service listening on port 5003" << std::endl;
        
        std::string line;
        std::getline(std::cin, line);
        
        listener.close().wait();
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}

