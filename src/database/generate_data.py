import csv
import random
from datetime import date, timedelta
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"

SELLERS = {
    "Bogotá": ["Carlos", "Andrea", "Daniel"],
    "Medellín": ["Laura", "Santiago", "Valentina"],
    "Cali": ["Andrés", "Camila", "Sebastián"],
}

PRODUCTS = {
    "Portátil": 2500000,
    "Monitor": 850000,
    "Teclado": 120000,
    "Mouse": 65000,
    "Audífonos": 180000,
    "Tablet": 1200000,
    "Impresora": 650000,
    "Webcam": 150000,
    "Disco SSD": 280000,
    "Memoria USB": 45000,
}


def generate_sales(num_records: int = 1000):
    rng = random.Random(42)

    start_date = date(2026, 1, 1)
    end_date = date(2026, 10, 31)
    days_range = (end_date - start_date).days

    sales = []

    for sale_id in range(1, num_records + 1):
        branch = rng.choice(list(SELLERS))
        seller = rng.choice(SELLERS[branch])
        product = rng.choice(list(PRODUCTS))

        sale_date = start_date + timedelta(
            days=rng.randint(0, days_range)
        )

        sales.append({
            "id": sale_id,
            "vendedor": seller,
            "sede": branch,
            "producto": product,
            "cantidad": rng.randint(1, 10),
            "precio": PRODUCTS[product],
            "fecha": sale_date.isoformat(),
        })

    return sales


def save_sales(sales, filename="ventas.csv"):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = DATA_DIR / filename

    fieldnames = [
        "id",
        "vendedor",
        "sede",
        "producto",
        "cantidad",
        "precio",
        "fecha",
    ]

    with file_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sales)

    return file_path


def main():
    sales = generate_sales()
    file_path = save_sales(sales)

    print(f"Generated {len(sales)} sales records.")
    print(f"CSV saved at: {file_path}")


if __name__ == "__main__":
    main()