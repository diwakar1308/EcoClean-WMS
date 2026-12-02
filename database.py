
import sqlite3
import os

# Database location
DATABASE = os.environ.get("DATABASE_PATH", os.path.join("data", "ecoclean.db"))


def get_connection():
    """Create a connection to the SQLite database."""
    try:
        os.makedirs(os.path.dirname(DATABASE) or ".", exist_ok=True)

        connection = sqlite3.connect(DATABASE)
        connection.row_factory = sqlite3.Row

        return connection

    except sqlite3.Error as error:
        print("Database connection error:", error)
        raise


def create_tables():
    """Create all required database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # User and admin login table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        # Complaint management table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Collection schedule table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                area TEXT NOT NULL,
                waste_type TEXT NOT NULL,
                collection_date TEXT NOT NULL,
                collection_time TEXT NOT NULL,
                status TEXT DEFAULT 'Scheduled'
            )
        """)

        connection.commit()
        print("Database tables created successfully!")

    except sqlite3.Error as error:
        connection.rollback()
        print("Table creation error:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
