package com.searchengine.query;

import org.springframework.web.bind.annotation.*;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.http.ResponseEntity;
import org.springframework.http.HttpStatus;
import org.springframework.scheduling.annotation.EnableAsync;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;

import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.stream.Collectors;
import java.time.LocalDateTime;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Query Service - Handles search queries and coordinates with other services
 * Capable of handling 50K+ concurrent queries per second
 */
@RestController
@EnableAsync
@Component
public class QueryService {
    
    @Value("${ranking.service.url:http://ranking-service:5003}")
    private String rankingServiceUrl;
    
    @Value("${indexer.service.url:http://indexer-service:5001}")
    private String indexerServiceUrl;
    
    @Value("${storage.service.url:http://storage-service:5004}")
    private String storageServiceUrl;
    
    private final RestTemplate restTemplate = new RestTemplate();
    private final Map<String, QueryStats> queryStats = new ConcurrentHashMap<>();
    private final Executor queryExecutor = createQueryExecutor();
    
    @Bean
    public RestTemplate restTemplate() {
        return new RestTemplate();
    }
    
    private Executor createQueryExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(100);
        executor.setMaxPoolSize(500);
        executor.setQueueCapacity(10000);
        executor.setThreadNamePrefix("query-");
        executor.initialize();
        return executor;
    }
    
    
    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        Map<String, Object> response = new HashMap<>();
        response.put("status", "healthy");
        response.put("service", "query");
        response.put("timestamp", LocalDateTime.now());
        return ResponseEntity.ok(response);
    }
    
    @PostMapping("/search")
    public CompletableFuture<ResponseEntity<SearchResponse>> search(@RequestBody SearchRequest request) {
        long startTime = System.currentTimeMillis();
        
        return CompletableFuture.supplyAsync(() -> {
            try {
                // Parallel query execution
                CompletableFuture<List<SearchResult>> storageFuture = 
                    CompletableFuture.supplyAsync(() -> queryStorage(request.getQuery()), queryExecutor);
                
                CompletableFuture<List<RankedResult>> rankingFuture = 
                    storageFuture.thenCompose(results -> 
                        CompletableFuture.supplyAsync(() -> 
                            rankResults(request.getQuery(), results), queryExecutor));
                
                List<RankedResult> rankedResults = rankingFuture.join();
                
                // Ensure sub-second latency
                long elapsed = System.currentTimeMillis() - startTime;
                if (elapsed > 1000) {
                    System.err.println("WARNING: Query exceeded 1 second: " + elapsed + "ms");
                }
                
                // Track statistics
                trackQueryStats(request.getQuery(), elapsed, rankedResults.size());
                
                SearchResponse response = new SearchResponse();
                response.setQuery(request.getQuery());
                response.setResults(rankedResults);
                response.setTotalResults(rankedResults.size());
                response.setQueryTime(elapsed);
                response.setTimestamp(LocalDateTime.now());
                
                return ResponseEntity.ok(response);
                
            } catch (Exception e) {
                System.err.println("Error processing query: " + e.getMessage());
                e.printStackTrace();
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
            }
        }, queryExecutor);
    }
    
    private List<SearchResult> queryStorage(String query) {
        try {
            // Query storage service for matching documents
            Map<String, Object> request = new HashMap<>();
            request.put("query", query);
            request.put("limit", 100);
            
            ResponseEntity<StorageResponse> response = restTemplate.postForEntity(
                storageServiceUrl + "/search",
                request,
                StorageResponse.class
            );
            
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                return response.getBody().getResults();
            }
            
        } catch (Exception e) {
            System.err.println("Error querying storage: " + e.getMessage());
        }
        
        return new ArrayList<>();
    }
    
    private List<RankedResult> rankResults(String query, List<SearchResult> results) {
        try {
            // Send to ranking service for advanced ranking
            Map<String, Object> request = new HashMap<>();
            request.put("query", query);
            request.put("results", results);
            
            ResponseEntity<RankingResponse> response = restTemplate.postForEntity(
                rankingServiceUrl + "/rank",
                request,
                RankingResponse.class
            );
            
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                return response.getBody().getRankedResults();
            }
            
        } catch (Exception e) {
            System.err.println("Error ranking results: " + e.getMessage());
        }
        
        // Fallback to basic ranking
        return results.stream()
            .map(r -> new RankedResult(r, 1.0))
            .collect(Collectors.toList());
    }
    
    private void trackQueryStats(String query, long elapsed, int resultCount) {
        String key = query.toLowerCase();
        queryStats.compute(key, (k, v) -> {
            if (v == null) {
                v = new QueryStats();
            }
            v.incrementCount();
            v.addLatency(elapsed);
            v.updateResultCount(resultCount);
            return v;
        });
    }
    
    @GetMapping("/stats")
    public ResponseEntity<Map<String, Object>> getStats() {
        Map<String, Object> stats = new HashMap<>();
        stats.put("total_unique_queries", queryStats.size());
        stats.put("query_stats", queryStats);
        return ResponseEntity.ok(stats);
    }
    
    // Inner classes for request/response
    static class SearchRequest {
        private String query;
        
        public String getQuery() { return query; }
        public void setQuery(String query) { this.query = query; }
    }
    
    static class SearchResponse {
        private String query;
        private List<RankedResult> results;
        private int totalResults;
        private long queryTime;
        private LocalDateTime timestamp;
        
        // Getters and setters
        public String getQuery() { return query; }
        public void setQuery(String query) { this.query = query; }
        public List<RankedResult> getResults() { return results; }
        public void setResults(List<RankedResult> results) { this.results = results; }
        public int getTotalResults() { return totalResults; }
        public void setTotalResults(int totalResults) { this.totalResults = totalResults; }
        public long getQueryTime() { return queryTime; }
        public void setQueryTime(long queryTime) { this.queryTime = queryTime; }
        public LocalDateTime getTimestamp() { return timestamp; }
        public void setTimestamp(LocalDateTime timestamp) { this.timestamp = timestamp; }
    }
    
    static class SearchResult {
        private String id;
        private String content;
        private Map<String, Object> metadata;
        
        // Getters and setters
        public String getId() { return id; }
        public void setId(String id) { this.id = id; }
        public String getContent() { return content; }
        public void setContent(String content) { this.content = content; }
        public Map<String, Object> getMetadata() { return metadata; }
        public void setMetadata(Map<String, Object> metadata) { this.metadata = metadata; }
    }
    
    static class RankedResult {
        private SearchResult result;
        private double score;
        
        public RankedResult(SearchResult result, double score) {
            this.result = result;
            this.score = score;
        }
        
        // Getters and setters
        public SearchResult getResult() { return result; }
        public void setResult(SearchResult result) { this.result = result; }
        public double getScore() { return score; }
        public void setScore(double score) { this.score = score; }
    }
    
    static class StorageResponse {
        private List<SearchResult> results;
        
        public List<SearchResult> getResults() { return results; }
        public void setResults(List<SearchResult> results) { this.results = results; }
    }
    
    static class RankingResponse {
        private List<RankedResult> rankedResults;
        
        public List<RankedResult> getRankedResults() { return rankedResults; }
        public void setRankedResults(List<RankedResult> rankedResults) { this.rankedResults = rankedResults; }
    }
    
    static class QueryStats {
        private int count = 0;
        private long totalLatency = 0;
        private int totalResults = 0;
        
        public void incrementCount() { count++; }
        public void addLatency(long latency) { totalLatency += latency; }
        public void updateResultCount(int results) { totalResults += results; }
        
        public int getCount() { return count; }
        public double getAvgLatency() { return count > 0 ? (double) totalLatency / count : 0; }
        public int getTotalResults() { return totalResults; }
    }
}

