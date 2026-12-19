from pathlib import Path
import duckdb
import json

RAW_DIR_FEED = Path(__file__).resolve().parent.parent / "data" / "raw" / "asteroids" / "feed"
RAW_DIR_BROWSE = Path(__file__).resolve().parent.parent / "data" / "raw" / "asteroids" / "browse"
WAREHOUSE_DIR = Path(__file__).resolve().parent.parent / "data" / "warehouse" / "space"
DB_PATH = WAREHOUSE_DIR / "space.duckdb"
TABLE_FEED = "bronze.asteroids_feed_raw"
TABLE_BROWSE = "bronze.asteroids_browse_raw"

def raw_files(dir, pattern):
    files = sorted(dir.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No files found in {dir.name}, extract first.")
    return files

def load_to_database(files, table, db_path):
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(db_path) as conn:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS bronze")
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {table} (
                source_file VARCHAR,
                payload JSON)
            """
        )
        conn.execute(f"DELETE FROM {table}")
        for path in files:
            text = path.read_text(encoding='utf-8')
            conn.execute(
                f"INSERT INTO {table} (source_file, payload) VALUES (?, ?::JSON)",
                [path.name, text]
            )
        count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    return count


if __name__ == "__main__":
    feed_files = raw_files(RAW_DIR_FEED, "feed_*.json")
    browse_files = raw_files(RAW_DIR_BROWSE, "page_*.json")
    feed_count = load_to_database(feed_files, TABLE_FEED, DB_PATH)
    browse_count = load_to_database(browse_files, TABLE_BROWSE, DB_PATH)
    print(f"{feed_count} feed windows, {browse_count} browse pages")
