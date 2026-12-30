# Phase 5: Dockerize your MedGemma Healthcare AI application.

Step 1: Check Docker in WSL2
Open your WSL2 Ubuntu terminal and run:
docker --version
docker compose version
docker info


We need Docker Engine and the Compose plugin available inside Ubuntu. Since we're keeping MedGemma on EC2, we don't need Docker Desktop or a local model container.

If Docker is not installed, install it before step 2 below.
Step 2: Prepare the Docker files
From your project directory:
cd ~/medgemma-healthcare-ai

Create a Dockerfile:
nano Dockerfile

Add:
```
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY frontend/ ./frontend/
COPY data/ ./data/
COPY ingestion/ ./ingestion/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
Create .dockerignore:
nano .dockerignore

Add:
```
venv/
__pycache__/
*.pyc
.pytest_cache/
.git/
.env
*.pem
*.key
```
This prevents unnecessary files, credentials and your local virtual environment from entering the image.
Step 3: Configure Docker Compose
Create the Compose file:
nano compose.yaml

Add:
```
services:
  healthcare-ai:
    build: .
    container_name: medgemma-healthcare-ai

    network_mode: host

    environment:
      OLLAMA_URL: http://127.0.0.1:11434
      OLLAMA_MODEL: medgemma:latest
      HF_HOME: /app/.cache

    volumes:
      - embedding-cache:/app/.cache

    restart: unless-stopped

volumes:
  embedding-cache:
```

Why host networking? Your SSH tunnel currently exposes Ollama at localhost:11434 inside WSL2. With native Linux Docker host networking, the container can use that same address.

This configuration assumes Docker Engine is running directly inside WSL2. We'll verify that before building.

Step 4: Keep the EC2 connection alive
In a separate WSL2 terminal, establish your existing SSH tunnel:
ssh -i /path/to/your-key.pem \
  -L 11434:localhost:11434 \
  ec2-user@YOUR_EC2_PUBLIC_IP


In another terminal, test the connection:
curl http://localhost:11434/api/tags

You should see your medgemma:latest model.

Do not expose port 11434 publicly in your EC2 security group.
Step 5: Build and run
Once Docker and the SSH tunnel are confirmed:
cd ~/medgemma-healthcare-ai

docker compose build
docker compose up -d

Check the container:
docker compose ps
docker compose logs -f


Then test:
curl http://localhost:8000/health


And open these URLs in your Windows browser:
- Frontend: http://localhost:8000/ui
- API documentation: http://localhost:8000/docs
Test with:
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What causes pneumonia?"}'

