# book-service/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI(title="Book Service")

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("DB_NAME", "bookbazaar")
DB_USER = os.getenv("DB_USER", "bookuser")
DB_PASS = os.getenv("DB_PASS", "bookpass")
DB_PORT = int(os.getenv("DB_PORT", 5432))

def get_conn():
    return psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASS)

class BookIn(BaseModel):
    title: str
    author: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
def list_books():
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, author FROM books ORDER BY id;")
            rows = cur.fetchall()
            return rows

@app.post("/books", status_code=201)
def create_book(payload: BookIn):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO books (title, author) VALUES (%s, %s) RETURNING id;", (payload.title, payload.author))
            book_id = cur.fetchone()[0]
            conn.commit()
            return {"id": book_id, "title": payload.title, "author": payload.author}
