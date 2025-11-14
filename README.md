# E-Commerce Synthetic Data Project

This project generates realistic-but-fake e-commerce datasets, loads them into a SQLite database, and ships a ready-made analytics query that summarizes customer revenue.

## Repository Structure

- `data/` – generated CSV files and the resulting `ecommerce.db` database.
- `scripts/`
  - `generate_data.py` – builds consistent CSV files with valid foreign keys.
  - `ingest_sqlite.py` – creates/clears tables and ingests the CSV data into SQLite.
  - `run_sql.py` – executes the bundled SQL query without requiring the sqlite3 CLI.
- `sql/order_revenue_by_customer.sql` – multi-table join that reports per-customer metrics.
- `README.md` – project overview and instructions (this file).

## Generating Synthetic CSV Data

Run the generator once (or whenever you want fresh data). Each CSV contains 20–50 rows with referential integrity guarantees:

```bash
python scripts/generate_data.py
```

The script produces:

- `data/users.csv`
- `data/products.csv`
- `data/orders.csv`
- `data/order_items.csv`
- `data/payments.csv`

Orders always reference existing users, order-items reference valid orders and products, and payments reference valid orders.

## Loading Data into SQLite

Ingest the CSVs into `data/ecommerce.db`:

```bash
python scripts/ingest_sqlite.py
```

What the ingestion script does:

1. Creates all required tables (`users`, `products`, `orders`, `order_items`, `payments`).
2. Temporarily disables foreign key constraints, purges previous data (child tables first), and re-enables constraints.
3. Inserts data in parent → child order to maintain referential integrity.
4. Logs row counts for every table and confirms the database path when finished.

## Running the Analytics Query Without sqlite3 CLI

Execute the prepared SQL join with:

```bash
python scripts/run_sql.py
```

`run_sql.py` connects to `data/ecommerce.db`, reads `sql/order_revenue_by_customer.sql`, and prints a neat table showing each customer’s total orders, items, and spend—no sqlite3 CLI required.

## End-to-End Workflow

1. `python scripts/generate_data.py`
2. `python scripts/ingest_sqlite.py`
3. `python scripts/run_sql.py`

This end-to-end pipeline regenerates data, rebuilds the SQLite database, and outputs the revenue-by-customer summary in one go.

