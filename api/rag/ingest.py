
import os
import uuid
from typing import List, Dict, Any

import numpy as np
import redis
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from redis.commands.search.field import TextField, VectorField
from redis.commands.search.index_definition import IndexDefinition, IndexType


REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_URL = os.getenv("REDIS_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}")

INDEX_NAME = os.getenv("INDEX_NAME", "rag_index")
DOC_PREFIX = os.getenv("DOC_PREFIX", "doc:")

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

VECTOR_DIM = int(os.getenv("VECTOR_DIM", "384"))
DISTANCE_METRIC = os.getenv("DISTANCE_METRIC", "COSINE")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "120"))

DOCUMENTS_DIR = os.getenv("DOCUMENTS_DIR", "documents")


redis_client = redis.from_url(REDIS_URL, decode_responses=False)
embedding_model = SentenceTransformer(EMBEDDING_MODEL)


def check_redis_connection() -> bool:
    try:
        redis_client.ping()
        return True
    except Exception:
        return False


def create_vector_index() -> None:
    try:
        redis_client.ft(INDEX_NAME).info()
        print(f"ℹ️ Index déjà existant : {INDEX_NAME}")
        return

    except Exception:
        schema = [
            TextField("content"),
            TextField("source"),
            TextField("file_name"),
            VectorField(
                "embedding",
                "HNSW",
                {
                    "TYPE": "FLOAT32",
                    "DIM": VECTOR_DIM,
                    "DISTANCE_METRIC": DISTANCE_METRIC,
                    "INITIAL_CAP": 1000,
                    "M": 16,
                    "EF_CONSTRUCTION": 200,
                },
            ),
        ]

        definition = IndexDefinition(
            prefix=[DOC_PREFIX],
            index_type=IndexType.HASH,
        )

        redis_client.ft(INDEX_NAME).create_index(
            fields=schema,
            definition=definition,
        )

        print(f"✅ Index HNSW créé : {INDEX_NAME}")


def read_txt_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        return file.read()


def read_pdf_file(file_path: str) -> str:
    reader = PdfReader(file_path)

    pages_text = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages_text.append(text)

    return "\n".join(pages_text)


def read_document(file_path: str) -> str:
    file_path_lower = file_path.lower()

    if file_path_lower.endswith(".txt"):
        return read_txt_file(file_path)

    if file_path_lower.endswith(".pdf"):
        return read_pdf_file(file_path)

    return ""


def split_text_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> List[str]:
    text = text.replace("\n", " ").strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def ingest_texts(
    texts: List[str],
    source: str = "manual",
    file_name: str = "manual"
) -> Dict[str, Any]:
    if not texts:
        raise ValueError("La liste des textes est vide")

    cleaned_texts = [
        text.strip()
        for text in texts
        if text and text.strip()
    ]

    if not cleaned_texts:
        raise ValueError("Aucun texte valide à ingérer")

    create_vector_index()

    embeddings = embedding_model.encode(
        cleaned_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    stored_keys = []

    for text, embedding in zip(cleaned_texts, embeddings):
        doc_id = str(uuid.uuid4())
        redis_key = f"{DOC_PREFIX}{doc_id}"

        embedding_bytes = np.asarray(
            embedding,
            dtype=np.float32
        ).tobytes()

        redis_client.hset(
            redis_key,
            mapping={
                "content": text,
                "source": source,
                "file_name": file_name,
                "embedding": embedding_bytes,
            },
        )

        stored_keys.append(redis_key)

    return {
        "message": "Documents ingérés avec succès",
        "source": source,
        "file_name": file_name,
        "chunks_count": len(stored_keys),
        "redis_keys": stored_keys,
    }


def ingest_documents_from_folder(
    folder_path: str = DOCUMENTS_DIR
) -> Dict[str, Any]:
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Dossier introuvable : {folder_path}")

    total_chunks = 0
    all_keys = []
    files_processed = []

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        if not os.path.isfile(file_path):
            continue

        if not (
            filename.lower().endswith(".txt")
            or filename.lower().endswith(".pdf")
        ):
            continue

        print(f"📄 Lecture du fichier : {filename}")

        content = read_document(file_path)
        chunks = split_text_into_chunks(content)

        if not chunks:
            print(f"⚠️ Aucun texte extrait : {filename}")
            continue

        result = ingest_texts(
            texts=chunks,
            source="documents_folder",
            file_name=filename
        )

        total_chunks += result["chunks_count"]
        all_keys.extend(result["redis_keys"])
        files_processed.append(filename)

    if total_chunks == 0:
        raise ValueError("Aucun document valide trouvé à ingérer")

    return {
        "message": "Ingestion du dossier terminée",
        "files_processed": files_processed,
        "total_chunks": total_chunks,
        "redis_keys": all_keys,
    }


def count_documents() -> int:
    count = 0

    for _ in redis_client.scan_iter(match=f"{DOC_PREFIX}*"):
        count += 1

    return count


def clear_documents() -> Dict[str, Any]:
    deleted = 0

    for key in redis_client.scan_iter(match=f"{DOC_PREFIX}*"):
        redis_client.delete(key)
        deleted += 1

    return {
        "message": "Documents supprimés",
        "deleted_count": deleted,
    }