#!/bin/bash

set -e

echo "Starting deployment..."

# Start Minikube if not running
if ! minikube status | grep -q "Running"; then
    echo "Starting Minikube..."
    minikube start --driver=docker --cpus=2 --memory=4096
fi

# Set Docker environment to use Minikube's Docker daemon
eval $(minikube -p minikube docker-env)

echo "Building Docker image..."
docker build -t product-api:latest ./app

echo "Deploying Kubernetes manifests..."
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/fastapi.yaml
kubectl apply -f k8s/prometheus.yaml
kubectl apply -f k8s/grafana.yaml

echo "Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app=postgres --timeout=180s
kubectl wait --for=condition=ready pod -l app=mongodb --timeout=180s
sleep 10  # Give other pods some time to start

echo "Checking pod status..."
kubectl get pods

echo "Setting up port forwarding..."
echo "Port forwarding will run in the background. Use 'pkill -f kubectl' to stop later."

# Port forwarding for services
kubectl port-forward svc/fastapi-service 30001:8000 &
kubectl port-forward svc/prometheus-service 30002:9090 &
kubectl port-forward svc/grafana-service 30003:3000 &

echo ""
echo "Deployment completed!"
echo "Services available at:"
echo "   FastAPI:     http://localhost:30001"
echo "   Prometheus:  http://localhost:30002"
echo "   Grafana:     http://localhost:30003"
echo ""
echo "API Endpoints:"
echo "   GET    http://localhost:30001/products/"
echo "   POST   http://localhost:30001/products/"
echo "   DELETE http://localhost:30001/products/{id}"
echo "   Health: http://localhost:30001/health"
echo "   Metrics: http://localhost:30001/metrics"
echo ""
echo "To stop port forwarding: pkill -f kubectl"