from pathlib import Path
from app.config import Config
import json

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from google import genai

from app.config import Config
from app.llm_client import embed_text

def load_faq(path:Path)->list[dict]:
    
    with open(path,'r',encoding="utf-8") as f:
        
        return json.load(f)
    
def find_context(question,faq):
    
    question_lower = question.lower()
    best_match = None
    best_score = 0
    context = ""
    for item in faq:
            # Compter les mots en commun
        item_words = set(item["question"].lower().split())
        question_words = set(question_lower.split())
        score = len(item_words & question_words)
            
        if score > best_score:
            best_score = score
            best_match = item
        
        # Si aucun match trouvé, on donne un contexte vide
    if best_match is None or best_score == 0:
        context = "Aucune information trouvée dans la FAQ."
    else:
        context = f"Question de référence : {best_match['question']}\nRéponse : {best_match['answer']}"
        
    return context


def search_similar_chunks(
    question: str,
    client: genai.Client,
    top_k: int = 3,
    min_similarity: float = 0.5,
) -> list[dict]:
    """Vectorise la question et récupère les top_k chunks les plus proches dans PostgreSQL."""
    # 1. Transforme la question utilisateur en vecteur de 768 nombres (même modèle que l'ingestion)
    query_vector = Vector(embed_text(client, question))

    # 2. Interroge PostgreSQL avec l'opérateur <=> (distance cosinus de pgvector)
    #    distance cosinus = 0 (identique) à 2 (opposé) -> similarité = 1 - distance
    with psycopg.connect(Config.DATABASE_URL) as conn:
        register_vector(conn)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT content, source, 1 - (embedding <=> %s) AS similarity
                FROM documents
                ORDER BY embedding <=> %s
                LIMIT %s;
                """,
                (query_vector, query_vector, top_k),
            )
            rows = cur.fetchall()

    # 3. Filtre les résultats trop éloignés (ex. questions hors périmètre)
    results = []
    for content, source, similarity in rows:
        if similarity >= min_similarity:
            results.append(
                {
                    "content": content,
                    "source": source,
                    "similarity": round(float(similarity), 3),
                }
            )
    return results


def retrieve_context(question: str, client: genai.Client, top_k: int = 3) -> str:
    """Formate les meilleurs chunks en un bloc de contexte prêt pour le prompt."""
    matches = search_similar_chunks(question, client, top_k=top_k)

    if not matches:
        return "Aucune information trouvée dans la base documentaire."

    # Assemble les chunks avec leur fichier source (prépare les citations de la semaine 2)
    parts = [
        f"[Source: {m['source']} | similarité: {m['similarity']}]\n{m['content']}"
        for m in matches
    ]
    return "\n\n".join(parts)