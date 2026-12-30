import requests
import pytest

from unittest.mock import Mock
from app.medgemma import check_model, generate_response


def test_check_model_available(monkeypatch):
    mock_response = Mock()

    mock_response.json.return_value = {
        "models": [
            {"name": "medgemma:latest"}
        ]
    }

    mock_response.raise_for_status = Mock()

    monkeypatch.setattr(
        "app.medgemma.requests.get",
        lambda *args, **kwargs: mock_response
    )

    assert check_model() is True


def test_check_model_unavailable(monkeypatch):
    mock_response = Mock()

    mock_response.json.return_value = {
        "models": [
            {"name": "other-model"}
        ]
    }

    mock_response.raise_for_status = Mock()

    monkeypatch.setattr(
        "app.medgemma.requests.get",
        lambda *args, **kwargs: mock_response
    )

    assert check_model() is False


def test_generate_response_success(monkeypatch):
    mock_response = Mock()

    mock_response.json.return_value = {
        "model": "medgemma:latest",
        "message": {
            "content": "Pneumonia can be caused by bacteria."
        },
        "done": True,
        "total_duration": 1000000,
        "eval_count": 10
    }

    mock_response.raise_for_status = Mock()

    monkeypatch.setattr(
        "app.medgemma.requests.post",
        lambda *args, **kwargs: mock_response
    )

    result = generate_response(
        "What causes pneumonia?",
        "Pneumonia can be caused by bacteria."
    )

    assert result["model"] == "medgemma:latest"
    assert "bacteria" in result["response"]
    assert result["done"] is True


def test_generate_response_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.Timeout()

    monkeypatch.setattr(
        "app.medgemma.requests.post",
        timeout
    )

    with pytest.raises(RuntimeError, match="timed out"):
        generate_response("What causes pneumonia?")


def test_generate_response_connection_error(monkeypatch):
    def connection_error(*args, **kwargs):
        raise requests.ConnectionError("Connection refused")

    monkeypatch.setattr(
        "app.medgemma.requests.post",
        connection_error
    )

    with pytest.raises(RuntimeError, match="Unable to communicate"):
        generate_response("What causes pneumonia?")
        