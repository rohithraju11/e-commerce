#!/usr/bin/env python3
"""Load synthetic CSV data into a SQLite database with referential integrity."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import List, Sequence


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ecommerce.db"


SCHEMA_STATEMENTS: Sequence[str] = [
    """
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        signup_date TEXT NOT NULL,
        country TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        currency TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        status TEXT NOT NULL,
        shipping_method TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS order_items (
        order_item_id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders (order_id),
        FOREIGN KEY (product_id) REFERENCES products (product_id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS payments (
        payment_id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        payment_date TEXT NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
    )
    """,
]


def read_csv(filename: str) -> List[dict]:
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist. Run generate_data.py first.")
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def insert_all(conn: sqlite3.Connection) -> None:
    users = read_csv("users.csv")
    products = read_csv("products.csv")
    orders = read_csv("orders.csv")
    order_items = read_csv("order_items.csv")
    payments = read_csv("payments.csv")

    conn.executemany(
        "INSERT INTO users (user_id, name, email, signup_date, country) VALUES (?, ?, ?, ?, ?)",
        [
            (
                int(row["user_id"]),
                row["name"],
                row["email"],
                row["signup_date"],
                row["country"],
            )
            for row in users
        ],
    )
    print(f"Inserted {len(users)} users")

    conn.executemany(
        "INSERT INTO products (product_id, name, category, price, currency) VALUES (?, ?, ?, ?, ?)",
        [
            (
                int(row["product_id"]),
                row["name"],
                row["category"],
                float(row["price"]),
                row["currency"],
            )
            for row in products
        ],
    )
    print(f"Inserted {len(products)} products")

    conn.executemany(
        "INSERT INTO orders (order_id, user_id, order_date, status, shipping_method) VALUES (?, ?, ?, ?, ?)",
        [
            (
                int(row["order_id"]),
                int(row["user_id"]),
                row["order_date"],
                row["status"],
                row["shipping_method"],
            )
            for row in orders
        ],
    )
    print(f"Inserted {len(orders)} orders")

    conn.executemany(
        "INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?, ?)",
        [
            (
                int(row["order_item_id"]),
                int(row["order_id"]),
                int(row["product_id"]),
                int(row["quantity"]),
                float(row["unit_price"]),
            )
            for row in order_items
        ],
    )
    print(f"Inserted {len(order_items)} order_items")

    conn.executemany(
        "INSERT INTO payments (payment_id, order_id, amount, payment_method, payment_date, status) VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                int(row["payment_id"]),
                int(row["order_id"]),
                float(row["amount"]),
                row["payment_method"],
                row["payment_date"],
                row["status"],
            )
            for row in payments
        ],
    )
    print(f"Inserted {len(payments)} payments")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA foreign_keys = OFF;")

        for statement in SCHEMA_STATEMENTS:
            conn.execute(statement)

        # Clear existing data from child to parent while foreign keys are disabled
        for table in ["payments", "order_items", "orders", "products", "users"]:
            conn.execute(f"DELETE FROM {table}")

        insert_all(conn)

        conn.execute("PRAGMA foreign_keys = ON;")
        conn.commit()

    print(f"SQLite database created at {DB_PATH.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()

