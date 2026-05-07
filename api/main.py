

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import router
from rag.ingest import check_redis_connection, create_vector_index


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Démarrage de l'API RAG...")

    if check_redis_connection():
        print("✅ Redis Stack connecté")
        create_vector_index()
        print("✅ Index vectoriel prêt")
    else:
        print("❌ Redis Stack non disponible")

    yield

    print("🛑 Arrêt de l'API RAG")


app = FastAPI(
    title="API Chatbot RAG",
    description="RAG ",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Bienvenue dans l'API Chatbot RAG",
        "docs": "/docs",
        "endpoints": {
            "health": "GET /health",
            "ingest": "POST /ingest",
            "ingest_folder": "POST /ingest-folder",
            "retrieve": "POST /retrieve",
            "chat": "POST /chat",
            "delete_documents": "DELETE /documents",
        },
    }


app.include_router(router)