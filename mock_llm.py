from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Mock LLM")

class ChatRequest(BaseModel):
    model: str
    messages: list

@app.post("/v1/chat/completions")
async def chat(req: ChatRequest):
    # Simple echo response
    user_message = req.messages[-1].get("content", "")
    return {
        "choices": [
            {
                "message": {
                    "content": f"Mock response for: '{user_message}'"
                }
            }
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)