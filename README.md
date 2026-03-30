# 🚀 Mini AI Gateway Platform

A production‑ready AI gateway that routes requests to multiple LLM backends (mock, Google Gemini, with extensible architecture). Deployed on Kubernetes (Minikube) with full observability (Prometheus + Grafana), automated deployment, and custom metrics.

![Grafana Dashboard](dashboard.PNG)

---

## ✨ Features

- **AI Gateway** – FastAPI application that routes requests based on the `model` field.
- **Mock LLM** – Instant local response for testing.
- **Real LLM integration** – Code ready for Gemini (Google) and extensible to others (Tongyi, etc.).
- **Kubernetes deployment** – Manifests for Deployments, Services, ConfigMaps, Secrets.
- **Observability** – Prometheus metrics (`/metrics`) + Grafana dashboards.
- **Automation** – PowerShell script (`deploy.ps1`) to rebuild, reload images, and redeploy.
- **Full control** – Retry logic with exponential backoff, circuit breaker pattern, error handling.

---

## 🧠 Architecture
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ Client │ ──▶ │ AI Gateway │ ──▶ │ Mock LLM │
│ (curl / browser)│ │ (FastAPI) │ │ (local) │
└─────────────────┘ └─────────────────┘ └─────────────────┘
│
▼
┌─────────────────┐
│ Gemini API │
│ (real) │
└─────────────────┘
│
▼
┌─────────────────┐
│ Prometheus │
│ (metrics) │
└─────────────────┘
│
▼
┌─────────────────┐
│ Grafana │
│ (visualization) │
└─────────────────┘


---

## 🛠️ Technologies Used

| Area               | Tools / Frameworks                                                                 |
|--------------------|------------------------------------------------------------------------------------|
| **Language**       | Python 3.9+                                                                        |
| **Web Framework**  | FastAPI, Uvicorn                                                                   |
| **LLM Integration**| Google Gemini API (via `requests`), retries with `tenacity`                        |
| **Container**      | Docker, Dockerfile                                                                 |
| **Orchestration**  | Kubernetes (Minikube), kubectl                                                     |
| **Observability**  | Prometheus (metrics), Grafana (dashboards), Loki (logs – optional)                 |
| **Automation**     | PowerShell (`deploy.ps1`)                                                          |
| **Version Control**| Git, GitHub                                                                        |

---

## 📦 Prerequisites

- Windows 10/11 (or WSL)
- Docker Desktop (with Kubernetes enabled)
- Minikube (latest)
- kubectl
- Helm (optional, for Prometheus installation)
- Python 3.9+ (for local testing)

---

## 🚀 Deployment (Step‑by‑Step)

### 1. Clone the repository
```bash
git clone https://github.com/MISHU-KHONDOKER/ai-gateway-platform.git
cd ai-gateway-platform


2. Start Minikube

minikube start --driver=docker


3. Install Prometheus & Grafana (using Helm)

kubectl create namespace monitoring
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install prometheus prometheus-community/kube-prometheus-stack -n monitoring


4. Build and load Docker images

docker build -t ai-gateway:latest .
docker build -f Dockerfile.mock -t mock-llm:latest .
minikube image load ai-gateway:latest
minikube image load mock-llm:latest


5. Apply Kubernetes manifests

kubectl apply -f k8s/

6. (Optional) Add Gemini secret – replace with your key

kubectl create secret generic gemini-api-key --from-literal=GEMINI_API_KEY=your-actual-key

7. Configure Prometheus to scrape gateway metrics

# podmonitor.yaml (in k8s/)
apiVersion: monitoring.coreos.com/v1
kind: PodMonitor
metadata:
  name: ai-gateway
  namespace: monitoring
  labels:
    release: prometheus
spec:
  selector:
    matchLabels:
      app: ai-gateway
  namespaceSelector:
    matchNames:
    - default
  podMetricsEndpoints:
  - port: http
    path: /metrics


8. Port‑forward the gateway and Grafana

# Gateway
kubectl port-forward service/ai-gateway-service 8080:8080

# Grafana (in another terminal)
kubectl port-forward -n monitoring svc/prometheus-grafana 8089:80

9. Test the mock endpoint

Invoke-WebRequest -Method POST -Uri http://localhost:8080/v1/chat/completions -ContentType "application/json" -Body '{"model":"test","messages":[{"role":"user","content":"Hello"}]}'

10. Access Grafana

URL: http://localhost:8089

Login: admin / prom-operator

Add Prometheus data source (URL: http://prometheus-kube-prometheus-prometheus.monitoring:9090)

Explore metrics: gateway_requests_total, gateway_request_duration_seconds, etc.




🎯 Adding Real Gemini (or other LLMs)

Create a Kubernetes secret:

kubectl create secret generic gemini-api-key --from-literal=GEMINI_API_KEY=your-key

Update the deployment to inject the secret (already present in k8s/gateway-deployment.yaml).

Redeploy:

kubectl apply -f k8s/gateway-deployment.yaml
kubectl rollout restart deployment/ai-gateway

Test:

Invoke-WebRequest -Method POST -Uri http://localhost:8080/v1/chat/completions -ContentType "application/json" -Body '{"model":"gemini","messages":[{"role":"user","content":"What is AI?"}]}'

📊 Observability & Metrics
Custom metrics are exposed at /metrics using prometheus_client.

Prometheus scrapes the endpoint every 15 seconds.

Grafana dashboards visualize:

Request rate (rate(gateway_requests_total[1m]))

Average latency (gateway_request_duration_seconds_sum / gateway_request_duration_seconds_count)

Error count (gateway_errors_total)


🧪 Automation Script

.\deploy.ps1

(If you get a permission error, run Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass first.)


🧩 Challenges & Solutions
Challenge	Solution
Network restrictions (Gemini API unreachable)	Added a mock backend for development; code is ready to use a proxy or switch to a domestic LLM.
Prometheus not scraping custom metrics	Used a PodMonitor with correct labels (app=ai-gateway) and port name (http). Also added annotations as fallback.
Kubernetes secret key name mismatch	Ensured the secret key GEMINI_API_KEY matches the key field in the deployment's valueFrom.
Docker images not available in Minikube	Used minikube image load after building images.
Pod stuck in CreateContainerConfigError	Verified the secret exists and the key reference is correct.


🚀 Future Improvements

Add a Chinese LLM (e.g., Tongyi Qianwen) with a similar integration.

Implement a circuit breaker for each backend.

Use a service mesh (e.g., Istio) for advanced traffic management.

Deploy on a cloud cluster (AKS, EKS, GKE) with a load balancer.

Add a web UI (Streamlit) for easy interaction.


📚 Acknowledgements

LangChain – inspiration for retry logic.

Prometheus & Grafana – observability.

Google Gemini – for the LLM.


📄 License

MIT

👤 Author

MISHU-KHONDOKER



Feel free to reach out for questions or contributions.



---

