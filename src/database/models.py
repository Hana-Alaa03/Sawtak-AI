
from src.database.connection import get_connection


# ==============================
# Database Initialization
# ==============================

def initialize_database():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Chats Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                message_type TEXT NOT NULL
                    CHECK(message_type IN ('text', 'voice')),
                content TEXT,
                audio_path TEXT,
                transcription TEXT,
                raw_transcription TEXT,
                summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (chat_id)
                    REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)

        # Migration: Add raw_transcription if missing
        cursor.execute("PRAGMA table_info(messages)")

        columns = [
            column["name"]
            for column in cursor.fetchall()
        ]

        if "raw_transcription" not in columns:
            cursor.execute("""
                ALTER TABLE messages
                ADD COLUMN raw_transcription TEXT
            """)

        connection.commit()

    finally:
        connection.close()


# ==============================
# Create Chat
# ==============================

def create_chat(name):

    if not name or not name.strip():
        raise ValueError("Chat name cannot be empty.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO chats (name) VALUES (?)",
            (name.strip(),)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==============================
# Get All Chats
# ==============================

def get_all_chats():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM chats
            ORDER BY created_at DESC, id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_chat_summaries():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                chats.id,
                chats.name,
                chats.created_at,
                messages.message_type,
                SUBSTR(
                    CASE
                        WHEN messages.message_type = 'voice' THEN
                            COALESCE(
                                NULLIF(messages.transcription, ''),
                                NULLIF(messages.raw_transcription, ''),
                                'Voice note'
                            )
                        ELSE COALESCE(NULLIF(messages.content, ''), 'Text message')
                    END,
                    1,
                    120
                ) AS preview,
                messages.created_at AS last_message_at
            FROM chats
            LEFT JOIN messages
                ON messages.id = (
                    SELECT id
                    FROM messages AS latest
                    WHERE latest.chat_id = chats.id
                    ORDER BY latest.created_at DESC, latest.id DESC
                    LIMIT 1
                )
            ORDER BY
                COALESCE(messages.created_at, chats.created_at) DESC,
                chats.id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


# ==============================
# Delete Chat
# ==============================

def delete_chat(chat_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ==============================
# Add Message
# ==============================

def add_message(
    chat_id,
    message_type,
    content=None,
    audio_path=None,
    raw_transcription=None,
    transcription=None,
    summary=None
):

    if message_type not in ("text", "voice"):
        raise ValueError(
            "message_type must be 'text' or 'voice'."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO messages (
                chat_id,
                message_type,
                content,
                audio_path,
                raw_transcription,
                transcription,
                summary
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            chat_id,
            message_type,
            content,
            audio_path,
            raw_transcription,
            transcription,
            summary
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==============================
# Get Chat Messages
# ==============================

def get_chat_messages(chat_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM messages
            WHERE chat_id = ?
            ORDER BY created_at ASC, id ASC
        """, (chat_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_message_summary(message_id, summary):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE messages
            SET summary = ?
            WHERE id = ?
            """,
            (summary, message_id),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_message(message_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM messages WHERE id = ?",
            (message_id,),
        )
        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()