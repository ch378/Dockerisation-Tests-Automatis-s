# tests/test_ingest.py

import pytest


@pytest.mark.asyncio
async def test_ingest_documents(async_client, test_documents):
    """
    Test d'ingestion de documents dans Redis Stack.
    """
    print("\n==============================")
    print("TEST: Ingestion de documents")
    print("INPUT: POST /ingest")
    print("DOCUMENTS:", test_documents)

    payload = {
        "texts": test_documents,
        "source": "pytest_documents"
    }

    response = await async_client.post("/ingest", json=payload)

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Documents ingérés avec succès"
    assert data["source"] == "pytest_documents"
    assert data["chunks_count"] > 0
    assert len(data["redis_keys"]) == data["chunks_count"]

    print("RESULT: PASS")
    print("==============================")


@pytest.mark.asyncio
async def test_ingest_empty_documents_should_fail(async_client):
    """
    Test d'erreur : ingestion avec une liste vide.
    """
    print("\n==============================")
    print("TEST: Ingestion avec liste vide")
    print("INPUT: POST /ingest avec texts=[]")

    payload = {
        "texts": [],
        "source": "empty_test"
    }

    response = await async_client.post("/ingest", json=payload)

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code in [400, 422]

    print("RESULT: PASS")
    print("==============================")