import time
from app.config import Config
from pathlib import Path
from app.llm_client import create_gemini_client
import psycopg
from pgvector.psycopg import register_vector
from app.llm_client import embed_text

def chunk_text(text:str,chunk_size:int=400,overlap:int=80)->list[str] :
    """Découpe un texte en morceaux de taille fixe avec chevauchement."""
    
    # Sécurité : si overlap >= chunk_size, le curseur n'avancerait plus (boucle infinie)
    if overlap >= chunk_size:
        raise ValueError("Overlap doit etre strictement inferieur a chunk size")
    
    # Supprime les espaces inutiles au début et à la fin ; renvoie [] si le fichier est vide
    
    cleaned = text.strip()
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(cleaned):
        # Borne de fin du morceau courant
        end = start + chunk_size
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Si on a déjà atteint la fin du texte, on s'arrête
        if end >= len(cleaned):
            break

        # On avance de (chunk_size - overlap) pour garder les derniers caractères en commun
        start += chunk_size - overlap

    return chunks

def ingest_documents(docs_dir: Path = Config.DOCS_DIR) -> int:
    """Lit tous les fichiers .md de docs_dir, les découpe, les vectorise et les insère."""
    # Initialise le client Gemini une seule fois pour toute l'ingestion
    client = create_gemini_client()

    # Liste triée de tous les fichiers Markdown dans data/docs/
    md_files = sorted(docs_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"Aucun fichier .md trouvé dans {docs_dir}")

    total_chunks = 0

    # Ouvre une connexion PostgreSQL (fermée automatiquement à la sortie du bloc with)
    with psycopg.connect(Config.DATABASE_URL) as conn:
        # Apprend à psycopg à convertir automatiquement une list[float] Python en type VECTOR SQL
        register_vector(conn)

        with conn.cursor() as cur:
            # Vide la table avant réinsertion : tu peux relancer le script sans créer de doublons
            cur.execute("TRUNCATE TABLE documents RESTART IDENTITY;")

            for file_path in md_files:
                text = file_path.read_text(encoding="utf-8")
                chunks = chunk_text(text)

                for idx, chunk in enumerate(chunks):
                    # Calcule le vecteur de 768 nombres pour ce morceau précis
                    vector = embed_text(client, chunk)

                    # Insère le texte, le nom du fichier source, sa position et son vecteur
                    cur.execute(
                        """
                        INSERT INTO documents (content, source, chunk_index, embedding)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (chunk, file_path.name, idx, vector),
                    )
                    total_chunks += 1
                    # Petite pause pour rester confortable vis-à-vis des quotas gratuits
                    time.sleep(0.5)

                print(f"{file_path.name} : {len(chunks)} chunks insérés")

        # Valide définitivement toutes les insertions dans PostgreSQL
        conn.commit()

    print(f"Ingestion terminée : {total_chunks} chunks au total.")
    return total_chunks


# Permet d'exécuter ce fichier directement via : python -m app.ingestion
if __name__ == "__main__":
    ingest_documents()