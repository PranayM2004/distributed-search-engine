#!/bin/bash

# AWS Deployment Script for Search Engine

set -e

echo "Deploying Search Engine to AWS..."

# Configuration
AWS_REGION=${AWS_REGION:-us-east-1}
EKS_CLUSTER_NAME=${EKS_CLUSTER_NAME:-search-engine-cluster}
S3_BUCKET=${S3_BUCKET:-search-engine-artifacts}

# Build and push Docker images to ECR
echo "Building and pushing Docker images..."

# Create ECR repositories
aws ecr create-repository --repository-name search-engine/indexer --region $AWS_REGION || true
aws ecr create-repository --repository-name search-engine/query --region $AWS_REGION || true
aws ecr create-repository --repository-name search-engine/ranking --region $AWS_REGION || true
aws ecr create-repository --repository-name search-engine/storage --region $AWS_REGION || true

# Get ECR login
ECR_REGISTRY=$(aws ecr describe-repositories --region $AWS_REGION --query 'repositories[0].repositoryUri' --output text | sed 's|/.*||')
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REGISTRY

# Build and push images
cd services
for service in indexer query ranking storage; do
    echo "Building $service..."
    docker build -t search-engine/$service:latest ./$service/
    docker tag search-engine/$service:latest $ECR_REGISTRY/search-engine/$service:latest
    docker push $ECR_REGISTRY/search-engine/$service:latest
done

# Create S3 buckets
echo "Creating S3 buckets..."
aws s3 mb s3://search-engine-index --region $AWS_REGION || true
aws s3 mb s3://search-engine-storage --region $AWS_REGION || true
aws s3 mb s3://$S3_BUCKET --region $AWS_REGION || true

# Deploy to EKS
echo "Deploying to EKS..."
kubectl apply -f ../k8s/

# Set up auto-scaling
echo "Configuring auto-scaling..."
kubectl apply -f ../k8s/query-deployment.yaml

# Create CloudWatch alarms for monitoring
echo "Setting up CloudWatch alarms..."
aws cloudwatch put-metric-alarm \
    --alarm-name search-engine-high-cpu \
    --alarm-description "Alert when CPU usage is high" \
    --metric-name CPUUtilization \
    --namespace AWS/EKS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2 \
    --region $AWS_REGION

echo "Deployment complete!"

