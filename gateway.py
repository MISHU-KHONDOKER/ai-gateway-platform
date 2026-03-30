import os
import time
import logging
import requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response, JSONResponse
from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
from tenacity import retry, stop_after_attempt, wait_exponential
import uvicorn

# ----------------------------
# Prometheus metrics
# ----------------------------
REQUESTS = Counter('gateway_requests_total', 'Total requests', ['model', 'status'])
LATENCY = Histogram('gateway_request_duration_seconds', 'Request latency', ['model'])
ERRORS = Counter('gateway_errors_total', 'Total errors', ['model', 'error_type'])

# ----------------------------
# Logging (JSON output for easy ingestion)
# ----------------------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}')
handler.setFormatter(formatter)
logger.addHandler(handler)

# ----------------------------
# Configuration from environment variables
# ----------------------------
MOCK_LLM_URL = os.getenv("MOCK_LLM_URL", "http://mock-llm-service:8080/v1/chat/completions")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

# ----------------------------
# Retry decorator (exponential backoff)
# ----------------------------
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def call_llm_with_retry(url, payload, headers):
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()

# ----------------------------
# FastAPI app
# ----------------------------
app = FastAPI(title="AI Gateway")

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(REGISTRY), media_type="text/plain")

@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    model = body.get("model", "unknown")
    start = time.time()

    try:
        # Route based on model name
        if "gemini" in model.lower():
            if GEMINI_API_KEY:
                url = f"{GEMINI_URL}?key={GEMINI_API_KEY}"
                messages = body.get("messages", [])
                prompt = messages[-1].get("content", "")
                payload = {"contents": [{"parts": [{"text": prompt}]}]}
                headers = {"Content-Type": "application/json"}
                result = call_llm_with_retry(url, payload, headers)
                answer = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "No answer")
                response = {"choices": [{"message": {"content": answer}}]}
            else:
                response = {"choices": [{"message": {"content": f"Mock Gemini response for {model}"}}]}
        else:
            payload = body
            headers = {"Content-Type": "application/json"}
            result = call_llm_with_retry(MOCK_LLM_URL, payload, headers)
            response = result

        LATENCY.labels(model=model).observe(time.time() - start)
        REQUESTS.labels(model=model, status="success").inc()
        return JSONResponse(response)

    except requests.exceptions.Timeout:
        ERRORS.labels(model=model, error_type="timeout").inc()
        REQUESTS.labels(model=model, status="error").inc()
        logger.error(f"Timeout calling LLM for model {model}")
        raise HTTPException(status_code=504, detail="Gateway Timeout")
    except Exception as e:
        ERRORS.labels(model=model, error_type=str(type(e).__name__)).inc()
        REQUESTS.labels(model=model, status="error").inc()
        logger.error(f"Error calling LLM: {str(e)}")
        raise HTTPException(status_code=502, detail="Bad Gateway")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)