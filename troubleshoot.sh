#!/bin/bash

echo "Troubleshooting Minikube cluster..."

echo "1. Checking Minikube status..."
minikube status

echo "2. Checking Kubernetes nodes..."
kubectl get nodes

echo "3. Checking all pods..."
kubectl get pods --all-namespaces

echo "4. Checking services..."
kubectl get services

echo "5. If pods are failing, check logs with:"
echo "   kubectl logs <pod-name>"
echo "   kubectl describe pod <pod-name>"

# If specific pods are failing, you can check them individually
echo "6. Checking specific pod status..."
for app in postgres mongodb fastapi prometheus grafana; do
    echo "   $app:"
    kubectl get pods -l app=$app
done