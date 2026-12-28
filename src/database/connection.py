import sqlite3

from src.config.settings import DATABASE_PATH


# ==============================
# Database Connection
# ==============================
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection