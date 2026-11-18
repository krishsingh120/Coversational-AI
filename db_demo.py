from __future__ import annotations

from pathlib import Path
import sys

# Ensure repository root is on sys.path
REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sqlalchemy import text
from DB.database import engine, init_db


def run_sql(query: str):
    """Run a raw SQL query on the same DB configured in `DB/database.py`.

    Example:
        rows = run_sql("SELECT * FROM appointments")
        print(rows)
    """
    init_db()  # ensures the appointments table exists
    with engine.begin() as conn:
        result = conn.execute(text(query))
        return result.fetchall() if result.returns_rows else result.rowcount


if __name__ == "__main__":
    query = "SELECT * FROM appointments"
    print(f"Executing query: {query}")
    results = run_sql(query)
    if isinstance(results, list):
        print(f"Found {len(results)} appointment(s):")
        for row in results:
            print(row)
    else:
        print(f"Affected rows: {results}")
