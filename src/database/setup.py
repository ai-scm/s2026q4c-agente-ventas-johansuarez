import csv
import sqlite3
from contextlib import closing
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = BASE_DIR / "data" / "ventas.csv"
DB_PATH = BASE_DIR / "data" / "ventas.db"
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def create_database(connection):
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    connection.execute(schema)


def load_sales(connection, csv_path=CSV_PATH):
    with csv_path.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)

        sales = [
            (
                int(row["id"]),
                row["vendedor"],
                row["sede"],
                row["producto"],
                int(row["cantidad"]),
                int(row["precio"]),
                row["fecha"],
            )
            for row in reader
        ]

    connection.execute("DELETE FROM ventas")

    connection.executemany(
        """
        INSERT INTO ventas (
            id, vendedor, sede, producto,
            cantidad, precio, fecha
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        sales,
    )

    return len(sales)


def initialize_database(db_path=DB_PATH, csv_path=CSV_PATH):
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            create_database(connection)
            total_sales = load_sales(connection, csv_path)

    return total_sales


def main():
    total_sales = initialize_database()

    print("Database initialized successfully.")
    print(f"Loaded sales records: {total_sales}")
    print(f"Database path: {DB_PATH}")


if __name__ == "__main__":
    main()