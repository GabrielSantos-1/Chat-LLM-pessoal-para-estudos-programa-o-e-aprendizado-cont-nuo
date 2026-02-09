# backend/db/memory.py
import sqlite3
from backend.db.connection import get_db_connection

def add_memory(chat_id: str, content: str, kind: str = "note", tags: str = "", source: str = "chat") -> int:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO memories (chat_id, kind, tags, content, source) VALUES (?, ?, ?, ?, ?)",
        (chat_id, kind, tags, content, source)
    )
    conn.commit()
    mem_id = cur.lastrowid
    conn.close()
    return mem_id

def search_memories(chat_id: str, query: str, limit: int = 5) -> list[dict]:
    conn = get_db_connection()
    cur = conn.cursor()

    # FTS5: busca por match
    cur.execute(
        """
        SELECT m.id, m.content, m.tags, m.source, m.created_at
        FROM memories_fts f
        JOIN memories m ON m.id = f.rowid
        WHERE m.chat_id = ? AND memories_fts MATCH ?
        ORDER BY m.created_at DESC
        LIMIT ?
        """,
        (chat_id, query, limit)
    )
    rows = cur.fetchall()
    conn.close()

    return [
        {"id": r[0], "content": r[1], "tags": r[2], "source": r[3], "created_at": r[4]}
        for r in rows
    ]

def get_summary(chat_id: str) -> str:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT summary FROM chat_summaries WHERE chat_id = ?", (chat_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else ""

def upsert_summary(chat_id: str, summary: str) -> None:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO chat_summaries (chat_id, summary)
        VALUES (?, ?)
        ON CONFLICT(chat_id) DO UPDATE SET
          summary = excluded.summary,
          updated_at = CURRENT_TIMESTAMP
        """,
        (chat_id, summary)
    )
    conn.commit()
    conn.close()
