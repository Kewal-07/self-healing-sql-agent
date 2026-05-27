from pathlib import Path
import sqlite3


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "ecommerce.db"


def ensure_data_dir() -> None:
    """Create the data directory if it does not already exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_database_path() -> Path:
    ensure_data_dir()
    return DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    database_path = get_database_path()
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection
