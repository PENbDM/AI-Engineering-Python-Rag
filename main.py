import os
import sys
from enum import StrEnum
from pathlib import Path

import psycopg
from google import genai
from google.genai import types
from pgvector import Vector
from pgvector.psycopg import register_vector

from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
EMBEDDING_MODEL = "gemini-embedding-001"
DIMENSION = 768

DATABASE_URL = os.environ["DATABASE_URL"]


class EmbeddingTaskType(StrEnum):
    RETRIEVAL_DOCUMENT = "RETRIEVAL_DOCUMENT"
    RETRIEVAL_QUERY = "RETRIEVAL_QUERY"


def embed(text: list[str], task_type: EmbeddingTaskType) -> list[list[float]]:
    with genai.Client(api_key=os.environ['GEMINI_API_KEY']) as client:
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=DIMENSION,
            )
        )
    return [embedding.values for embedding in response.embeddings]


def index_documents():
    paths = (BASE_DIR / "data" / "docs").glob("*")
    doc_texts = [path.read_text(encoding="utf-8") for path in paths]
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS chunks (
                id SERIAL PRIMARY KEY,
                content TEXT not null,
                embedding vector({DIMENSION}) not null
            )
        """)
        register_vector(conn)

        vectors = embed(text=doc_texts, task_type=EmbeddingTaskType.RETRIEVAL_DOCUMENT)

        for text, vector in zip(doc_texts, vectors):
            conn.execute("""
                INSERT INTO chunks (content,embedding)
                VALUES (%s,%s)
            """, (text, Vector(vector)))


def search(question: str, top_k: int = 3):
    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        question_vector = Vector(embed([question], task_type=EmbeddingTaskType.RETRIEVAL_QUERY)[0])

        return conn.execute("""
            SELECT id,content,embedding <=> %s AS distance
            FROM chunks
            ORDER BY distance
            LIMIT %s
        """, (question_vector, top_k)
        ).fetchall()


def main():
    if "index" in sys.argv:
        index_documents()
        print('Document has been indexed')
        return

    while True:
        question = input("What do you want to do?")

        for id, content, distance in search(question):
            print(f"ID: {id} | Distance: {distance:.4f}")
            print(content)
            print("--------------------")


if __name__ == '__main__':
    main()
