

from typing import Dict, Any, List

import numpy as np
from redis.commands.search.query import Query

from rag.ingest import (
    redis_client,
    embedding_model,
    create_vector_index,
    INDEX_NAME,
)


def retrieve_relevant_chunks(
    question: str,
    top_k: int = 3
) -> Dict[str, Any]:
    if not question or not question.strip():
        raise ValueError("La question ne doit pas être vide")

    if top_k <= 0:
        raise ValueError("top_k doit être supérieur à 0")

    create_vector_index()

    query_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )[0]

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    ).tobytes()

    redis_query = (
        Query(f"*=>[KNN {top_k} @embedding $vector AS score]")
        .sort_by("score")
        .return_fields("content", "source", "file_name", "score")
        .dialect(2)
    )

    results = redis_client.ft(INDEX_NAME).search(
        redis_query,
        query_params={
            "vector": query_vector
        },
    )

    chunks: List[Dict[str, Any]] = []

    for doc in results.docs:
        content = doc.content
        source = doc.source
        file_name = doc.file_name

        if isinstance(content, bytes):
            content = content.decode("utf-8")

        if isinstance(source, bytes):
            source = source.decode("utf-8")

        if isinstance(file_name, bytes):
            file_name = file_name.decode("utf-8")

        chunks.append(
            {
                "content": content,
                "source": source,
                "file_name": file_name,
                "score": float(doc.score),
            }
        )

    return {
        "question": question,
        "top_k": top_k,
        "results_count": len(chunks),
        "chunks": chunks,
    }