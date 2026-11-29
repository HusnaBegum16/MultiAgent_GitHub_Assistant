
import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("PersonalMemory")

DB_PATH = Path(__file__).with_name("memory.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                information TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


@mcp.tool()
def save_memory(information: str) -> str:
    """Save a useful personal fact for future conversations."""

    initialize_database()

    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO memories (information) VALUES (?)",
            (information,)
        )

    return f"Memory saved: {information}"


@mcp.tool()
def search_memory(keyword: str) -> list:
    """Search saved memories using a keyword."""

    initialize_database()

    with get_connection() as conn:
        rows = conn.execute(
            "SELECT information FROM memories "
            "WHERE information LIKE ? ORDER BY id DESC",
            (f"%{keyword}%",)
        ).fetchall()

    return [row[0] for row in rows]


@mcp.tool()
def get_all_memories() -> list:
    """Retrieve all stored memories."""

    initialize_database()

    with get_connection() as conn:
        rows = conn.execute(
            "SELECT information FROM memories ORDER BY id"
        ).fetchall()

    return [row[0] for row in rows]


@mcp.tool()
def delete_memory(information: str) -> str:
    """Delete an exact saved memory."""

    initialize_database()

    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM memories WHERE information = ?",
            (information,)
        )

    if cursor.rowcount:
        return "Memory deleted successfully."

    return "Memory not found."


if __name__ == "__main__":
    initialize_database()
    mcp.run(transport="stdio")
