#!/usr/bin/env python3
"""Generate synthetic e-commerce CSV datasets with consistent relationships."""
from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

random.seed(42)


def daterange(start: datetime, end: datetime) -> datetime:
    """Return a random datetime between start and end."""
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def generate_users(count: int) -> List[Dict[str, str]]:
    first_names = [
        "Alex",
        "Jamie",
        "Jordan",
        "Taylor",
        "Morgan",
        "Riley",
        "Casey",
        "Avery",
        "Parker",
        "Emerson",
        "Dakota",
        "Skyler",
        "Shawn",
        "Aiden",
        "Reese",
    ]
    last_names = [
        "Smith",
        "Johnson",
        "Lee",
        "Brown",
        "Garcia",
        "Martinez",
        "Davis",
        "Lopez",
        "Miller",
        "Rodriguez",
        "Wilson",
        "Anderson",
        "Taylor",
        "Thomas",
        "Moore",
    ]
    countries = ["USA", "Canada", "UK", "Germany", "Australia", "Netherlands"]
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2024, 6, 30)

    users = []
    for user_id in range(1, count + 1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        name = f"{first} {last}"
        email = f"{first.lower()}.{last.lower()}{user_id}@example.com"
        signup_date = daterange(start_date, end_date).date().isoformat()
        users.append(
            {
                "user_id": user_id,
                "name": name,
                "email": email,
                "signup_date": signup_date,
                "country": random.choice(countries),
            }
        )
    return users


def generate_products(count: int) -> List[Dict[str, str]]:
    categories = {
        "Home": [
            "Smart Lamp",
            "Air Purifier",
            "Coffee Maker",
            "Robot Vacuum",
        ],
        "Electronics": [
            "Wireless Earbuds",
            "Bluetooth Speaker",
            "Fitness Tracker",
            "Portable Charger",
            "4K Monitor",
        ],
        "Outdoors": [
            "Insulated Water Bottle",
            "Camping Tent",
            "Hiking Backpack",
            "Portable Grill",
        ],
        "Office": [
            "Standing Desk",
            "Ergonomic Chair",
            "Noise-Canceling Headset",
            "LED Desk Lamp",
        ],
        "Accessories": [
            "Leather Wallet",
            "Travel Organizer",
            "Minimalist Watch",
        ],
    }
    products: List[Dict[str, str]] = []
    product_id = 1
    for category, names in categories.items():
        for name in names:
            if product_id > count:
                break
            price = round(random.uniform(19.0, 399.0), 2)
            products.append(
                {
                    "product_id": product_id,
                    "name": name,
                    "category": category,
                    "price": f"{price:.2f}",
                    "currency": "USD",
                }
            )
            product_id += 1
        if product_id > count:
            break
    # Pad in case categories list was shorter than count
    while len(products) < count:
        price = round(random.uniform(19.0, 399.0), 2)
        products.append(
            {
                "product_id": len(products) + 1,
                "name": f"Gadget {len(products) + 1}",
                "category": "Misc",
                "price": f"{price:.2f}",
                "currency": "USD",
            }
        )
    return products


def generate_orders(
    count: int, users: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    statuses = ["processing", "shipped", "delivered", "refunded"]
    shipping_methods = ["ground", "two-day", "overnight", "pickup"]
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 11, 1)

    orders: List[Dict[str, str]] = []
    for order_id in range(1, count + 1):
        user = random.choice(users)
        order_date = daterange(start_date, end_date).date().isoformat()
        orders.append(
            {
                "order_id": order_id,
                "user_id": user["user_id"],
                "order_date": order_date,
                "status": random.choice(statuses),
                "shipping_method": random.choice(shipping_methods),
            }
        )
    return orders


def generate_order_items(
    target_count: int,
    orders: List[Dict[str, str]],
    products: List[Dict[str, str]],
) -> Tuple[List[Dict[str, str]], Dict[int, float]]:
    """Ensure each order has ≥1 item while keeping total close to target_count."""
    product_lookup = {int(p["product_id"]): p for p in products}
    order_items: List[Dict[str, str]] = []
    order_totals: Dict[int, float] = {}
    order_item_id = 1

    # First pass: guarantee at least one item per order
    for order in orders:
        product = random.choice(products)
        quantity = random.randint(1, 3)
        unit_price = float(product["price"])
        subtotal = quantity * unit_price
        order_items.append(
            {
                "order_item_id": order_item_id,
                "order_id": order["order_id"],
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": f"{unit_price:.2f}",
            }
        )
        order_totals.setdefault(order["order_id"], 0.0)
        order_totals[order["order_id"]] += subtotal
        order_item_id += 1

    # Add extra items until reaching target_count (but not exceeding 50)
    max_items = min(50, target_count)
    while len(order_items) < max_items:
        order = random.choice(orders)
        product_id = random.choice(list(product_lookup.keys()))
        product = product_lookup[product_id]
        quantity = random.randint(1, 2)
        unit_price = float(product["price"])
        subtotal = quantity * unit_price
        order_items.append(
            {
                "order_item_id": order_item_id,
                "order_id": order["order_id"],
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": f"{unit_price:.2f}",
            }
        )
        order_totals.setdefault(order["order_id"], 0.0)
        order_totals[order["order_id"]] += subtotal
        order_item_id += 1

    return order_items, order_totals


def generate_payments(
    orders: List[Dict[str, str]], order_totals: Dict[int, float]
) -> List[Dict[str, str]]:
    methods = ["credit_card", "paypal", "apple_pay", "google_pay"]
    payments: List[Dict[str, str]] = []
    payment_id = 1
    for order in orders:
        order_id = order["order_id"]
        amount = round(order_totals.get(order_id, 0.0), 2)
        # Ensure non-zero for edge cases where totals might be zero
        if amount == 0:
            amount = round(random.uniform(20.0, 120.0), 2)
        payment_date = datetime.fromisoformat(order["order_date"]) + timedelta(
            days=random.randint(0, 5)
        )
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order_id,
                "amount": f"{amount:.2f}",
                "payment_method": random.choice(methods),
                "payment_date": payment_date.date().isoformat(),
                "status": "paid",
            }
        )
        payment_id += 1
    return payments


def write_csv(filename: str, rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print(f"Wrote {len(rows)} rows to {path.relative_to(BASE_DIR)}")


def main() -> None:
    user_count = 25
    product_count = 20
    order_count = 30
    target_order_items = 40  # will be capped at 50

    users = generate_users(user_count)
    products = generate_products(product_count)
    orders = generate_orders(order_count, users)
    order_items, order_totals = generate_order_items(target_order_items, orders, products)
    payments = generate_payments(orders, order_totals)

    write_csv(
        "users.csv",
        users,
        ["user_id", "name", "email", "signup_date", "country"],
    )
    write_csv(
        "products.csv",
        products,
        ["product_id", "name", "category", "price", "currency"],
    )
    write_csv(
        "orders.csv",
        orders,
        ["order_id", "user_id", "order_date", "status", "shipping_method"],
    )
    write_csv(
        "order_items.csv",
        order_items,
        ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
    )
    write_csv(
        "payments.csv",
        payments,
        ["payment_id", "order_id", "amount", "payment_method", "payment_date", "status"],
    )


if __name__ == "__main__":
    main()

