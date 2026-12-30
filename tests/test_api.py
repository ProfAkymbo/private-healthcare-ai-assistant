import pytest
from fastapi.testclient import TestClient

from app.main import app
import app.main as main


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["application"] == "MedGemma Healthcare AI"
    assert data["status"] == "running"
    assert data["model"] == "medgemma:latest"


def test_health_endpoint_success(monkeypatch):
    monkeypatch.setattr(
        main,
        "check_model",
        lambda: True
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["ollama"] == "connected"


def test_health_endpoint_model_unavailable(monkeypatch):
    monkeypatch.setattr(
        main,
        "check_model",
        lambda: False
    )

    response = client.get("/health")

    assert response.status_code == 503


def test_chat_success(monkeypatch):
    retrieved_documents = [
        {
            "text": "Pneumonia can be caused by bacteria and viruses.",
            "source": "pneumonia.txt",
            "score": 0.85
        }
    ]

    monkeypatch.setattr(
        main,
        "retrieve_documents",
        lambda question, top_k: retrieved_documents
    )

    monkeypatch.setattr(
        main,
        "build_context",
        lambda documents: "Pneumonia can be caused by bacteria and viruses."
    )

    monkeypatch.setattr(
        main,
        "generate_response",
        lambda question, context: {
            "response": "Pneumonia can be caused by bacteria and viruses.",
            "model": "medgemma:latest"
        }
    )

    response = client.post(
        "/chat",
        json={
            "question": "What causes pneumonia?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["model"] == "medgemma:latest"
    assert "bacteria" in data["answer"]

    assert data["sources"][0]["document"] == "pneumonia.txt"
    assert data["sources"][0]["similarity"] == 0.85


def test_chat_rejects_short_question():
    response = client.post(
        "/chat",
        json={
            "question": "Hi"
        }
    )

    assert response.status_code == 422


def test_chat_rejects_missing_question():
    response = client.post(
        "/chat",
        json={}
    )

    assert response.status_code == 422


def test_chat_rejects_question_exceeding_maximum_length():
    response = client.post(
        "/chat",
        json={
            "question": "A" * 6001
        }
    )

    assert response.status_code == 422


def test_chat_handles_retrieval_failure(monkeypatch):
    def failing_retrieval(question, top_k):
        raise RuntimeError("FAISS index unavailable")

    monkeypatch.setattr(
        main,
        "retrieve_documents",
        failing_retrieval
    )

    response = client.post(
        "/chat",
        json={
            "question": "What causes pneumonia?"
        }
    )

    assert response.status_code == 500
    assert "FAISS index unavailable" in response.json()["detail"]
    