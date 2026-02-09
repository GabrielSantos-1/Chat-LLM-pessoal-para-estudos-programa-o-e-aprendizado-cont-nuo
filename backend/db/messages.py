from backend.db.connection import get_db_connection
import uuid


def save_message(chat_id: str, role: str, content: str) -> None:
    """
    Persiste uma nova mensagem no banco de dados SQLite.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO messages (id, chat_id, role, content)
            VALUES (?, ?, ?, ?)
            """,
            (str(uuid.uuid4()), chat_id, role, content),
        )
        conn.commit()
    finally:
        conn.close()


def count_messages(chat_id: str) -> int:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM messages WHERE chat_id = ?", (chat_id,))
        row = cur.fetchone()
        return int(row[0] or 0)
    finally:
        conn.close()


def get_unique_chats():
    """
    Retorna uma lista de chats únicos para a barra lateral.
    Usa a PRIMEIRA mensagem do usuário (mais antiga) como título.
    Retorna: [{"id": chat_id, "title": content}, ...]
    """
    conn = get_db_connection()
    conn.row_factory = lambda cursor, row: {"id": row[0], "title": row[1]}
    cur = conn.cursor()

    try:
        # pega a primeira msg do usuário por chat usando subquery (determinístico)
        cur.execute(
            """
            SELECT m.chat_id, m.content
            FROM messages m
            JOIN (
                SELECT chat_id, MIN(created_at) AS first_time
                FROM messages
                WHERE role = 'user'
                GROUP BY chat_id
            ) firsts
            ON m.chat_id = firsts.chat_id AND m.created_at = firsts.first_time
            WHERE m.role = 'user'
            ORDER BY firsts.first_time DESC
            """
        )
        return cur.fetchall()
    finally:
        conn.close()


def get_all_messages_by_chat_id(chat_id: str):
    """
    Recupera o histórico completo de uma sessão específica.
    """
    conn = get_db_connection()

    class MessageRow:
        def __init__(self, role, content):
            self.role = role
            self.content = content

    conn.row_factory = lambda cursor, row: MessageRow(row[0], row[1])
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY created_at ASC
            """,
            (chat_id,),
        )
        return cur.fetchall()
    finally:
        conn.close()
