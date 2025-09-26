# order-service/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import requests

app = FastAPI(title="Order Service")

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("DB_NAME", "bookbazaar")
DB_USER = os.getenv("DB_USER", "bookuser")
DB_PASS = os.getenv("DB_PASS", "bookpass")
DB_PORT = int(os.getenv("DB_PORT", 5432))
BOOK_SERVICE_URL = os.getenv("BOOK_SERVICE_URL", "http://book-service:8000")

def get_conn():
    return psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASS)

class Item(BaseModel):
    book_id: int
    quantity: int

class OrderIn(BaseModel):
    customer: str
    items: list[Item]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/orders", status_code=201)
def create_order(payload: OrderIn):
    # validate books exist by calling Book Service
    book_ids = [it.book_id for it in payload.items]
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books")
        r.raise_for_status()
        books = r.json()
        existing_ids = {b["id"] for b in books}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to reach book service: {e}")

    if not set(book_ids).issubset(existing_ids):
        raise HTTPException(status_code=400, detail="One or more book_ids do not exist")

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO orders (customer) VALUES (%s) RETURNING id;", (payload.customer,))
            order_id = cur.fetchone()[0]
            for it in payload.items:
                cur.execute("INSERT INTO order_items (order_id, book_id, quantity) VALUES (%s, %s, %s);", (order_id, it.book_id, it.quantity))
            conn.commit()
            return {"order_id": order_id, "customer": payload.customer, "items": [it.dict() for it in payload.items]}

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, customer, created_at FROM orders WHERE id = %s;", (order_id,))
            order = cur.fetchone()
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            cur.execute("SELECT book_id, quantity FROM order_items WHERE order_id = %s;", (order_id,))
            items = cur.fetchall()
            order["items"] = items
            return order
