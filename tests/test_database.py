import sqlite3
from contextlib import closing

import pytest

from src.database import generate_data
from src.database.setup import initialize_database


@pytest.fixture
def sales_csv(tmp_path, monkeypatch):
    monkeypatch.setattr(generate_data, "DATA_DIR", tmp_path)

    sales = generate_data.generate_sales(100)

    return generate_data.save_sales(sales)


def test_initialize_database(tmp_path, sales_csv):
    db_path = tmp_path / "test_ventas.db"

    total = initialize_database(db_path, sales_csv)

    assert db_path.exists()
    assert total == 100

    with closing(sqlite3.connect(db_path)) as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM ventas"
        ).fetchone()

    assert result[0] == 100


def test_database_idempotency(tmp_path, sales_csv):
    db_path = tmp_path / "test_ventas.db"

    initialize_database(db_path, sales_csv)
    initialize_database(db_path, sales_csv)

    with closing(sqlite3.connect(db_path)) as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM ventas"
        ).fetchone()

    assert result[0] == 100


def test_database_constraints(tmp_path, sales_csv):
    db_path = tmp_path / "test_ventas.db"

    initialize_database(db_path, sales_csv)

    with closing(sqlite3.connect(db_path)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO ventas (
                    id, vendedor, sede, producto,
                    cantidad, precio, fecha
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    101, "Carlos", "Bogotá", "Monitor",
                    -5, 850000, "2026-01-01"
                ),
            )