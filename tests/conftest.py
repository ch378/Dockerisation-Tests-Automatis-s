# tests/conftest.py

import os
import pytest
import httpx


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


@pytest.fixture(scope="session")
def api_base_url():
    """
    URL de base de l'API FastAPI.
    Par défaut : http://localhost:8000
    """
    return API_BASE_URL


@pytest.fixture(scope="session")
def test_documents_path():
    """
    Chemin du fichier contenant les documents de test.
    """
    return os.path.join(
        os.path.dirname(__file__),
        "data",
        "test_documents.txt"
    )


@pytest.fixture(scope="session")
def test_documents(test_documents_path):
    """
    Charge les documents de test depuis tests/data/test_documents.txt.
    Chaque paragraphe devient un document.
    """
    with open(test_documents_path, "r", encoding="utf-8") as file:
        content = file.read()

    documents = [
        doc.strip()
        for doc in content.split("\n\n")
        if doc.strip()
    ]

    return documents


@pytest.fixture(scope="session")
async def async_client(api_base_url):
    """
    Client HTTPX asynchrone pour tester l'API.
    """
    async with httpx.AsyncClient(
        base_url=api_base_url,
        timeout=60.0
    ) as client:
        yield client


@pytest.fixture(scope="session", autouse=True)
async def clean_documents_before_tests(async_client):
    """
    Nettoie les documents avant le lancement des tests.
    Si l'endpoint DELETE /documents n'est pas encore disponible,
    on ne bloque pas les tests.
    """
    try:
        response = await async_client.delete("/documents")
        print("\n[SETUP] Nettoyage Redis avant tests")
        print("Output:", response.text)
    except Exception as e:
        print("\n[SETUP] Nettoyage ignoré :", str(e))