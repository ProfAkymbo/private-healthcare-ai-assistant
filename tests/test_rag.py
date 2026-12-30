from app.rag import build_context


def test_build_context_with_one_document():
    documents = [
        {
            "source": "pneumonia.txt",
            "text": "Pneumonia affects the lungs.",
            "score": 0.85
        }
    ]

    context = build_context(documents)

    assert "Source: pneumonia.txt" in context
    assert "Pneumonia affects the lungs." in context


def test_build_context_with_multiple_documents():
    documents = [
        {
            "source": "pneumonia.txt",
            "text": "Pneumonia affects the lungs.",
            "score": 0.85
        },
        {
            "source": "hypertension.txt",
            "text": "Hypertension means high blood pressure.",
            "score": 0.80
        }
    ]

    context = build_context(documents)

    assert "pneumonia.txt" in context
    assert "hypertension.txt" in context
    assert "Pneumonia affects the lungs." in context
    assert "high blood pressure" in context


def test_build_context_with_no_documents():
    context = build_context([])

    assert context == ""
    