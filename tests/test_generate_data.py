import csv

from src.database import generate_data


def test_generate_sales_count():
    sales = generate_data.generate_sales(1000)

    assert len(sales) == 1000


def test_sales_data_consistency():
    sales = generate_data.generate_sales(100)

    ids = set()

    for sale in sales:
        assert sale["cantidad"] > 0
        assert sale["precio"] > 0
        assert sale["sede"] in generate_data.SELLERS
        assert sale["vendedor"] in generate_data.SELLERS[sale["sede"]]
        assert sale["producto"] in generate_data.PRODUCTS
        assert sale["precio"] == generate_data.PRODUCTS[sale["producto"]]

        ids.add(sale["id"])

    assert len(ids) == len(sales)


def test_generate_sales_reproducibility():
    first_result = generate_data.generate_sales(100)
    second_result = generate_data.generate_sales(100)

    assert first_result == second_result


def test_save_sales(tmp_path, monkeypatch):
    monkeypatch.setattr(generate_data, "DATA_DIR", tmp_path)

    sales = generate_data.generate_sales(10)
    file_path = generate_data.save_sales(sales)

    assert file_path.exists()

    with file_path.open("r", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    assert len(records) == 10
    assert records[0]["id"] == str(sales[0]["id"])