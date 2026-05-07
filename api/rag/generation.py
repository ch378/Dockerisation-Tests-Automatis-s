
from typing import List, Dict, Any


def generate_answer(
    question: str,
    chunks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    if not question or not question.strip():
        raise ValueError("La question ne doit pas être vide")

    if not chunks:
        return {
            "answer": "Je n'ai trouvé aucun passage pertinent dans les documents.",
            "used_context": [],
        }

    context_text = ""

    for index, chunk in enumerate(chunks):
        context_text += (
            f"\nPassage {index + 1}\n"
            f"Fichier : {chunk.get('file_name', 'inconnu')}\n"
            f"Score : {chunk.get('score')}\n"
            f"Contenu : {chunk.get('content')}\n"
        )

    answer = (
        "Réponse basée sur les documents trouvés :\n\n"
        f"Question : {question}\n\n"
        f"{context_text}\n\n"
        "Synthèse : Les passages ci-dessus sont les plus proches de la question. "
        "La réponse doit être formulée uniquement à partir de ces informations."
    )

    return {
        "answer": answer,
        "used_context": chunks,
    }