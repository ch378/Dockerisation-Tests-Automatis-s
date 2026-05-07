# tests/test_health.py

import pytest


@pytest.mark.asyncio
async def test_health_service(async_client):
    """
    Test de santé de l'API et de Redis.
    """
    print("\n==============================")
    print("TEST: Health check API + Redis")
    print("INPUT: GET /health")

    response = await async_client.get("/health")

    print("OUTPUT:", response.text)
    print("STATUS CODE:", response.status_code)

    assert response.status_code == 200

    data = response.json()

    assert data["api"] == "healthy"
    assert "redis" in data
    assert data["redis"] == "healthy"
    assert "documents_count" in data

    print("RESULT: PASS")
    print("==============================")