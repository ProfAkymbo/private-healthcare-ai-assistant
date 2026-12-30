# Phase 2 - Verifying WSL2 to EC2 Communication
Before writing the application, verify that the WSL2 terminal environment can communicate with the EC2 server through the SSH tunnel.
```
ssh -i demoKey.pem -L 11434:localhost:11434 ec2-user@184.195.167.23
```
Run these commands in the second WSL2 terminal after opening SSH tunnel:
```
curl http://localhost:11434/api/tags
```

Then:
```
curl http://localhost:11434/api/chat \
-H "Content-Type: application/json" \
-d '{
  "model": "medgemma:latest",
  "messages": [
    {
      "role": "user",
      "content": "Explain what hypertension means in simple educational language."
    }
  ],
  "stream": false
}'
```

## Next milestone
 Once this works, create app/medgemma.py and app/main.py. Then, build your first FastAPI healthcare AI endpoint.

> **Warning:** Use synthetic or public educational documents during development. **Do not send identifiable patient information** to this experimental system. MedGemma's outputs require clinical validation and human oversight before any clinical use.

if WSL2 Ubuntu environment can successfully communicate with MedGemma running on EC2.

and both tests passed:
1. /api/tags returned your installed MedGemma models.
2. /api/chat successfully sent a prompt and received a generated response.

Phase 2: Build your FastAPI application
We'll create a REST API that accepts a question, forwards it to Ollama on EC2, and returns MedGemma's response.

Our first API will have three endpoints:
| Endpoint    | Purpose                          |
|-------------|----------------------------------|
| GET /       | Application information          |
| GET /health | Check Ollama connectivity        |
| POST /chat  | Send questions to MedGemma       |

Step 1. Create the application files
In your WSL2 Ubuntu terminal:
cd ~/medgemma-healthcare-ai

mkdir -p app
touch app/__init__.py


Create app/medgemma.py:
nano app/medgemma.py


Paste:
import os
import requests

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)
MODEL = os.getenv("OLLAMA_MODEL", "medgemma:latest")

def check_model():
    """Check if the MedGemma model is available in Ollama."""
    response = requests.get(
        f"{OLLAMA_URL}/api/tags",
        timeout=10
    )
    response.raise_for_status()
    models = response.json().get("models", [])
    return any(
        model.get("name") == MODEL
        for model in models
    )

def generate_response(question: str):
    """Send a question to MedGemma through Ollama."""
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False
    }
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json=payload,
        timeout=60
    )
    response.raise_for_status()
    data = response.json()
    # Adjust this depending on Ollama's response format
    return data.get("message", {}).get("content", "")
            }
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        answer = generate_response(request.question)
        return {
            "question": request.question,
            "answer": answer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    response = requests.get(
        f"{OLLAMA_URL}/api/tags",
        timeout=10
    )
    response.raise_for_status()
    models = response.json().get("models", [])
    return any(
        model.get("name") == MODEL
        for model in models
    )

def generate_response(question: str):
    """Send a question to MedGemma through Ollama."""
    payload = {
        "model": MODEL,
        "messages": [



Save with CTRL + O, press Enter, then CTRL + X.
Step 2. Create the FastAPI application
nano app/main.py


Paste:
from fastapi import FastAPI, HTTPExceptionfrom pydantic import BaseModel, Fieldfrom app.medgemma import (    check_model,    generate_response)app = FastAPI(    title="MedGemma Healthcare AI API",    description="Educational AI application powered by MedGemma.",    version="1.0.0")class ChatRequest(BaseModel):    question: str = Field(        min_length=3,        max_length=6000    )@app.get("/")def home():    return {        "application": "MedGemma Healthcare AI",        "status": "running",        "model": "medgemma:latest"    }@app.get("/health")def health():    try:        available = check_model()


Step 3. Create requirements.txt
nano requirements.txt

Add:
```
fastapi
uvicorn[standard]
requests
pydantic
python-dotenv
pytest
httpx
faiss-cpu
fastembed
numpy
```

Activate your virtual environment:
``
source venv/bin/activate
```
Install dependencies:
pip install -r requirements.txt

Step 4. Start the FastAPI server
Make sure your SSH tunnel to EC2 is still running in another terminal.


Start the application:
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload


Expected result
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.


Step 5. Test your application
Open another WSL2 terminal.

Test 1: Application health
curl http://localhost:8000/health


Expected:
{
  "status": "healthy",
  "ollama": "connected",
  "model": "medgemma:latest"
}


Test 2: Ask MedGemma a question through FastAPI
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{
  "question": "Explain the difference between Type 1 and Type 2 diabetes in simple educational language."
}'


You should receive a JSON response containing the question and MedGemma's answer.

Test 3: Open interactive API documentation
FastAPI Swagger documentation

http://localhost:8000/docs

What we have achieved
1. MedGemma installed on AWS EC2
   
   Ollama is serving the model.
2. Secure connectivity established
   
   WSL2 communicates with Ollama using SSH tunnelling.
3. FastAPI backend created
   
   Our application now has an API interface to MedGemma.
4. Next: RAG implementation
   
   We'll add medical educational documents, embeddings, document retrieval and context-aware generation.
One security consideration: this is currently a local development API, not an authenticated production service. Keep it bound to localhost and use synthetic or public educational content only.

Next task: Implementing the RAG pipeline with FAISS, after the FastAPI application running /health and /chat endpoints both work.
