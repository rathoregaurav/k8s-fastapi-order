#!/bin/bash

echo "Restarting PostgreSQL with idempotent initialization..."

# Delete the existing PostgreSQL deployment
kubectl delete deployment postgres
kubectl delete configmap postgres-config
kubectl delete pvc postgres-pvc

echo "Waiting for resources to be deleted..."
sleep 10

# Reapply the fixed configuration
kubectl apply -f k8s/postgres.yaml

echo "Waiting for PostgreSQL to be ready..."
kubectl wait --for=condition=ready pod -l app=postgres --timeout=180s

echo "Checking PostgreSQL logs..."
kubectl logs -l app=postgres

echo "PostgreSQL restart completed!"