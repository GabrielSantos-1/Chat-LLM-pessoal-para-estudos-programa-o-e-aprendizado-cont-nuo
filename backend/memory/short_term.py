from typing import List, Dict
from backend.config import MAX_SHORT_MEMORY
from backend.db.connection import get_db_connection

def get_recent_messages(chat_id: str, limit: int = MAX_SHORT_MEMORY) -> List[Dict[str, str]]:
    """
    Retorna as últimas mensagens de um chat específico do banco SQLite.

    Args:
        chat_id (str): ID do chat.
        limit (int, opcional): Número máximo de mensagens a retornar. Padrão: MAX_SHORT_MEMORY.

    Returns:
        List[Dict[str, str]]: Lista de mensagens no formato [{"role": "...", "content": "..."}]
    """
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (chat_id, limit)
        )

        rows = cur.fetchall()
        rows.reverse()  # ordem cronológica

        return [{"role": role, "content": content} for role, content in rows]

    finally:
        conn.close()
