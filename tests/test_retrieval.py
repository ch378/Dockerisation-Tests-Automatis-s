# tests/test_retrieval.py

import pytest


@pytest.mark.asyncio
async def test_retrieve_relevant_chunks(async_client, test_documents):
    """
    Test de recherche sémantique après ingestion.
    """
    print("\n==============================")
    print("TEST: Recherche sémantique")
    print("STEP 1: Ingestion des documents de test")

    ingest_payload = {
        "texts": test_documents,
        "source": "pytest_retrieval"
    }

    ingest_response = await async_client.post(
        "/ingest",
        json=ingest_payload
    )

    print("INGEST OUTPUT:", ingest_response.text)
    assert ingest_response.status_code == 201

    print("STEP 2: Recherche avec POST /retrieve")

    retrieve_payload = {
        "question": "Qu'est-ce que Redis Stack ?",
        "top_k": 3
    }

    print("INPUT:", retrieve_payload)

    response = await async_client.post(
        "/retrieve",
        json=retrieve_payload
    )

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == retrieve_payload["question"]
    assert data["top_k"] == 3
    assert data["results_count"] > 0
    assert "chunks" in data
    assert len(data["chunks"]) > 0

    first_chunk = data["chunks"][0]

    assert "content" in first_chunk
    assert "source" in first_chunk
    assert "score" in first_chunk

    print("RESULT: PASS")
    print("==============================")


@pytest.mark.asyncio
async def test_retrieve_empty_question_should_fail(async_client):
    """
    Test d'erreur : question vide.
    """
    print("\n==============================")
    print("TEST: Recherche avec question vide")
    print("INPUT: POST /retrieve avec question=''")

    payload = {
        "question": "",
        "top_k": 3
    }

    response = await async_client.post("/retrieve", json=payload)

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code in [400, 422]

    print("RESULT: PASS")
    print("==============================")


@pytest.mark.asyncio
async def test_retrieve_invalid_top_k_should_fail(async_client):
    """
    Test d'erreur : top_k invalide.
    """
    print("\n==============================")
    print("TEST: Recherche avec top_k invalide")
    print("INPUT: POST /retrieve avec top_k=0")

    payload = {
        "question": "Explique FastAPI",
        "top_k": 0
    }

    response = await async_client.post("/retrieve", json=payload)

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code in [400, 422]

    print("RESULT: PASS")
    print("==============================")