
import os

from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


# Predefined user accounts
DEFAULT_USERS = [
    {
        "username": "diwakar",
        "password": "ecoclean",
        "role": "user"
    },
    {
        "username": "dhiya",
        "password": "ecoclean",
        "role": "user"
    },
    {
        "username": "toshith",
        "password": "ecoclean",
        "role": "user"
    }
]

# Administrator account
DEFAULT_ADMIN = {
    "username": os.environ.get("ADMIN_USERNAME", "admin"),
    "password": os.environ.get("ADMIN_PASSWORD", "admin123"),
    "role": "admin"
}


def create_default_accounts():
    """Insert default user and admin accounts into the database."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        accounts = DEFAULT_USERS + [DEFAULT_ADMIN]

        for account in accounts:

            # Convert password into a secure hash
            hashed_password = generate_password_hash(
                account["password"]
            )

            cursor.execute("""
                INSERT OR IGNORE INTO users
                (username, password, role)
                VALUES (?, ?, ?)
            """, (
                account["username"],
                hashed_password,
                account["role"]
            ))

        connection.commit()
        print("Default accounts created successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def validate_login(username, password, required_role):
    """Check username, password and account role."""

    if not username or not password:
        return False

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT * FROM users
            WHERE username = ?
        """, (username.strip().lower(),))

        account = cursor.fetchone()

        if account is None:
            return False

        if account["role"] != required_role:
            return False

        if check_password_hash(account["password"], password):
            return {
                "id": account["id"],
                "username": account["username"],
                "role": account["role"]
            }

        return False

    finally:
        connection.close()


def user_login(username, password):
    """Authenticate a normal user."""

    return validate_login(username, password, "user")


def admin_login(username, password):
    """Authenticate an administrator."""

    return validate_login(username, password, "admin")


if __name__ == "__main__":
    create_default_accounts()
