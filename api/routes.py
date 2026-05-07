# routes.py

from typing import List

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from rag.ingest import (
    check_redis_connection,
    ingest_texts,
    ingest_documents_from_folder,
    count_documents,
    clear_documents,
)

from rag.retrieval import retrieve_relevant_chunks
from rag.generation import generate_answer


router = APIRouter()


class IngestRequest(BaseModel):
    texts: List[str] = Field(
        ...,
        examples=[
            [
                "FastAPI est un framework Python moderne pour créer des APIs.",
                "Redis Stack permet de stocker et rechercher des vecteurs.",
                "Le RAG combine recherche documentaire et génération de réponse."
            ]
        ],
    )
    source: str = Field(default="manual", examples=["manual"])


class RetrieveRequest(BaseModel):
    question: str = Field(
        ...,
        examples=["Qu'est-ce que Redis Stack ?"],
    )
    top_k: int = Field(default=3, ge=1, examples=[3])


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        examples=["Explique le fonctionnement d'un chatbot RAG."],
    )
    top_k: int = Field(default=3, ge=1, examples=[3])


@router.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    redis_status = check_redis_connection()

    return {
        "api": "healthy",
        "redis": "healthy" if redis_status else "unhealthy",
        "documents_count": count_documents() if redis_status else 0,
    }


@router.post("/ingest", status_code=status.HTTP_201_CREATED)
def ingest(request: IngestRequest):
    try:
        return ingest_texts(
            texts=request.texts,
            source=request.source,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant l'ingestion : {str(e)}",
        )


@router.post("/ingest-folder", status_code=status.HTTP_201_CREATED)
def ingest_folder():
    try:
        return ingest_documents_from_folder()

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant l'ingestion du dossier : {str(e)}",
        )


@router.post("/retrieve", status_code=status.HTTP_200_OK)
def retrieve(request: RetrieveRequest):
    try:
        result = retrieve_relevant_chunks(
            question=request.question,
            top_k=request.top_k,
        )

        if result["results_count"] == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Aucun passage pertinent trouvé",
            )

        return result

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant la recherche : {str(e)}",
        )


@router.post("/chat", status_code=status.HTTP_200_OK)
def chat(request: ChatRequest):
    try:
        retrieval_result = retrieve_relevant_chunks(
            question=request.question,
            top_k=request.top_k,
        )

        generation_result = generate_answer(
            question=request.question,
            chunks=retrieval_result["chunks"],
        )

        return {
            "question": request.question,
            "retrieval": retrieval_result,
            "answer": generation_result["answer"],
            "used_context": generation_result["used_context"],
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant le chat RAG : {str(e)}",
        )


@router.delete("/documents", status_code=status.HTTP_200_OK)
def delete_documents():
    try:
        return clear_documents()

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant la suppression : {str(e)}",
        )