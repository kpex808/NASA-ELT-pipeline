from pathlib import Path
import duckdb
import json


RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "exoplanets"
WAREHOUSE_DIR = Path(__file__).resolve().parent.parent / "data" / "warehouse" / "space"
DB_PATH = WAREHOUSE_DIR / "space.duckdb"
TABLE = "bronze.exoplanets_raw"

def latest_raw_file():
    files = list(RAW_DIR.glob("exoplanets_*.json"))
    if not files:
        raise FileNotFoundError(f"No files found, extract first.")
    return max(files, key=lambda path: path.stat().st_mtime)


def load_to_database(path, db_path):
    planets = json.loads(path.read_text(encoding="utf-8"))
    extracted_at = path.stem.removeprefix("exoplanets_")
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(db_path) as conn:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS bronze")
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE} (
                extracted_at VARCHAR,
                payload JSON)
            """
        )
        conn.execute(f"DELETE FROM {TABLE}")
        conn.executemany(
            f"INSERT INTO {TABLE} (extracted_at, payload) VALUES (?, ?::JSON)",
            [(extracted_at, json.dumps(planet)) for planet in planets],
        )
        count = conn.execute(f"SELECT count(*) FROM {TABLE}").fetchone()[0]
    return count

if __name__ == "__main__":
    path = latest_raw_file()
    count = load_to_database(path, DB_PATH)
    print(f"{count} planets from {path.name}")
