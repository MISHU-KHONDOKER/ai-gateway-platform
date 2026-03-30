# deploy.ps1
Write-Host "Building Docker images..." -ForegroundColor Cyan
docker build -t ai-gateway:latest .
docker build -f Dockerfile.mock -t mock-llm:latest .

Write-Host "Loading images into Minikube..." -ForegroundColor Cyan
.\minikube image load ai-gateway:latest
.\minikube image load mock-llm:latest

Write-Host "Applying Kubernetes manifests..." -ForegroundColor Cyan
kubectl apply -f k8s/

Write-Host "Restarting gateway to pick up changes..." -ForegroundColor Cyan
kubectl rollout restart deployment/ai-gateway

Write-Host "Waiting for pods to be ready..." -ForegroundColor Cyan
kubectl wait --for=condition=ready pod -l app=ai-gateway --timeout=60s
kubectl wait --for=condition=ready pod -l app=mock-llm --timeout=60s

Write-Host "Deployment complete! Use 'kubectl port-forward service/ai-gateway-service 8080:8080' to access the gateway." -ForegroundColor Green