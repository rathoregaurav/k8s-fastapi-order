# Rebuild the Docker image with the corrected code
docker build -t product-api:latest ./app

# Delete the current failing deployment
kubectl delete deployment fastapi-app

# Wait for the pod to be deleted
sleep 10

# Redeploy FastAPI
kubectl apply -f k8s/fastapi.yaml

# Check the status
kubectl get pods -l app=fastapi

# Watch the logs to see if it starts properly
kubectl logs -l app=fastapi -f