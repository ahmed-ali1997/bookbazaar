-- db-init/init.sql
CREATE DATABASE bookbazaar;

-- connect to the new DB (works inside psql script)
\c bookbazaar

CREATE TABLE IF NOT EXISTS books (
  id SERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  author TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
  id SERIAL PRIMARY KEY,
  customer TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
  id SERIAL PRIMARY KEY,
  order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
  book_id INTEGER NOT NULL,
  quantity INTEGER NOT NULL
);

-- seed one book
INSERT INTO books (title, author) VALUES ('The Minimal Guide to Microservices', 'A. Developer');
