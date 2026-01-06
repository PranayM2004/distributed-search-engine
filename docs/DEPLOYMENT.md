# Deployment Guide

## Prerequisites

- Docker and Docker Compose
- Kubernetes cluster (minikube or EKS)
- AWS CLI configured
- kubectl installed

## Local Deployment

### 1. Start all services with Docker Compose

```bash
docker-compose up -d
```

### 2. Verify services are running

```bash
curl http://localhost:5001/health  # Indexer
curl http://localhost:5002/health  # Query
curl http://localhost:5004/health  # Storage
```

### 3. Index some documents

```bash
curl -X POST http://localhost:5001/index \
  -H "Content-Type: application/json" \
  -d '{
    "id": "doc1",
    "content": "This is a test document",
    "metadata": {"category": "test"}
  }'
```

### 4. Perform a search

```bash
curl -X POST http://localhost:5002/search \
  -H "Content-Type: application/json" \
  -d '{"query": "test document"}'
```

## Kubernetes Deployment

### 1. Build Docker images

```bash
cd services/indexer && docker build -t search-engine/indexer:latest .
cd ../query && docker build -t search-engine/query:latest .
cd ../ranking && docker build -t search-engine/ranking:latest .
cd ../storage && docker build -t search-engine/storage:latest .
```

### 2. Apply Kubernetes configurations

```bash
kubectl apply -f k8s/
```

### 3. Check deployment status

```bash
kubectl get deployments
kubectl get pods
kubectl get services
```

### 4. Access services

```bash
# Port forward to access services
kubectl port-forward service/query-service 5002:5002
```

## AWS Deployment

### 1. Set up infrastructure with CloudFormation

```bash
aws cloudformation create-stack \
  --stack-name search-engine-infra \
  --template-body file://aws/cloudformation.yaml \
  --capabilities CAPABILITY_IAM
```

### 2. Deploy using deployment script

```bash
chmod +x aws/deploy.sh
./aws/deploy.sh
```

### 3. Configure auto-scaling

The HPA (Horizontal Pod Autoscaler) is automatically configured in `k8s/query-deployment.yaml`. Monitor scaling:

```bash
kubectl get hpa query-service-hpa
```

## Monitoring

### View logs

```bash
# Docker Compose
docker-compose logs -f query-service

# Kubernetes
kubectl logs -f deployment/query-service
```

### Metrics

- Service health endpoints: `/health`
- Query statistics: `/stats`
- Indexer statistics: `/stats`

## Troubleshooting

### Services not starting

1. Check Docker logs: `docker-compose logs`
2. Verify ports are not in use
3. Check environment variables

### Kubernetes issues

1. Check pod status: `kubectl describe pod <pod-name>`
2. Check service endpoints: `kubectl get endpoints`
3. Review events: `kubectl get events`

### Performance issues

1. Check resource limits in Kubernetes
2. Monitor auto-scaling metrics
3. Review query latency statistics

