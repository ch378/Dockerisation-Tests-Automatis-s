# tests/test_chat.py

import pytest


@pytest.mark.asyncio
async def test_chat_rag_pipeline(async_client, test_documents):
    """
    Test du pipeline RAG complet :
    ingestion → retrieval → génération.
    """
    print("\n==============================")
    print("TEST: Pipeline RAG complet")
    print("STEP 1: Ingestion des documents")

    ingest_payload = {
        "texts": test_documents,
        "source": "pytest_chat"
    }

    ingest_response = await async_client.post(
        "/ingest",
        json=ingest_payload
    )

    print("INGEST OUTPUT:", ingest_response.text)
    assert ingest_response.status_code == 201

    print("STEP 2: Chat RAG avec POST /chat")

    chat_payload = {
        "question": "Explique le rôle de Redis Stack dans un chatbot RAG.",
        "top_k": 3
    }

    print("INPUT:", chat_payload)

    response = await async_client.post(
        "/chat",
        json=chat_payload
    )

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == chat_payload["question"]
    assert "retrieval" in data
    assert "answer" in data
    assert "used_context" in data

    assert isinstance(data["answer"], str)
    assert len(data["answer"]) > 0

    assert isinstance(data["used_context"], list)
    assert len(data["used_context"]) > 0

    retrieval = data["retrieval"]

    assert retrieval["results_count"] > 0
    assert "chunks" in retrieval

    print("RESULT: PASS")
    print("==============================")


@pytest.mark.asyncio
async def test_chat_empty_question_should_fail(async_client):
    """
    Test d'erreur : chat avec question vide.
    """
    print("\n==============================")
    print("TEST: Chat avec question vide")
    print("INPUT: POST /chat avec question=''")

    payload = {
        "question": "",
        "top_k": 3
    }

    response = await async_client.post("/chat", json=payload)

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code in [400, 422]

    print("RESULT: PASS")
    print("==============================")