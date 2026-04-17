from csv import DictReader
from pathlib import Path


def load_table_column_mapping() -> list[dict[str, str]]:
    mapping_file = Path(__file__).resolve().parents[2] / "mappings" / "table_column_mapping.csv"
    rows: list[dict[str, str]] = []
    with mapping_file.open("r", encoding="utf-8") as f:
        reader = DictReader(f)
        for row in reader:
            rows.append(row)
    return rows
