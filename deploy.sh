#!/bin/bash

# Build the Docker image
docker build -t product-api:latest ./app

# Start Minikube (if not running)
minikube start

# Enable ingress (optional)
minikube addons enable ingress

# Deploy all services
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/fastapi.yaml
kubectl apply -f k8s/prometheus.yaml
kubectl apply -f k8s/grafana.yaml

# Wait for services to be ready
kubectl wait --for=condition=ready pod -l app=postgres --timeout=300s
kubectl wait --for=condition=ready pod -l app=mongodb --timeout=300s

# Get Minikube IP
MINIKUBE_IP=$(minikube ip)

echo "Deployment completed!"
echo "FastAPI: http://$MINIKUBE_IP:30001"
echo "Prometheus: http://$MINIKUBE_IP:30002"
echo "Grafana: http://$MINIKUBE_IP:30003"
echo ""
echo "API Endpoints:"
echo "  GET  http://$MINIKUBE_IP:30001/products/"
echo "  POST http://$MINIKUBE_IP:30001/products/"
echo "  DELETE http://$MINIKUBE_IP:30001/products/{id}"