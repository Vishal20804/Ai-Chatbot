
import sqlite3
from pathlib import Path


# Database file location
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "chatbot.db"


# Create database connection
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    # Return rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create database tables
def create_tables():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Chats table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (chat_id)
                    REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)

        # Index for faster message retrieval
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_chat_id
            ON messages(chat_id)
        """)

        connection.commit()

        print("Database tables created successfully!")

    finally:
        connection.close()


def create_chat(title="New Chat"):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO chats (title)
            VALUES (?)
            """,
            (title,)
        )

        connection.commit()

        chat_id = cursor.lastrowid

        return {
            "id": chat_id,
            "title": title
        }

    finally:
        connection.close()


def save_message(chat_id, role, content):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, role, content)
        )
        cursor.execute(
            """
            UPDATE chats
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (chat_id,)
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()

def chat_exists(chat_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM chats WHERE id = ?",
            (chat_id,)
        )

        return cursor.fetchone() is not None

    finally:
        connection.close()

def get_chat_history(chat_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
            """,
            (chat_id,)
        )

        messages = cursor.fetchall()

        return [dict(message) for message in messages]

    finally:
        connection.close()


def get_all_chats():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, title, created_at, updated_at
            FROM chats
            ORDER BY updated_at DESC
        """)

        chats = cursor.fetchall()

        return [dict(chat) for chat in chats]

    finally:
        connection.close()

def rename_chat(chat_id, new_title):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE chats
            SET title = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_title, chat_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_chat(chat_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            DELETE FROM chats
            WHERE id = ?
            """,
            (chat_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()