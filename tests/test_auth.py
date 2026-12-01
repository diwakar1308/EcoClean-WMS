
import sqlite3
import pytest

import auth
from werkzeug.security import generate_password_hash


# Create a temporary database for testing
@pytest.fixture
def test_database(tmp_path, monkeypatch):

    database_path = tmp_path / "test.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)

    # Add sample user
    connection.execute("""
        INSERT INTO users (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "testuser",
        generate_password_hash("user123"),
        "user"
    ))

    # Add sample admin
    connection.execute("""
        INSERT INTO users (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "testadmin",
        generate_password_hash("admin123"),
        "admin"
    ))

    connection.commit()
    connection.close()

    # Use the temporary database during testing
    def get_test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(auth, "get_connection", get_test_connection)


# Test 1: Valid user login
def test_valid_user_login(test_database):

    result = auth.user_login("testuser", "user123")

    assert result is not False
    assert result["username"] == "testuser"
    assert result["role"] == "user"


# Test 2: Invalid user password
def test_invalid_user_password(test_database):

    result = auth.user_login("testuser", "wrongpassword")

    assert result is False


# Test 3: Valid admin login
def test_valid_admin_login(test_database):

    result = auth.admin_login("testadmin", "admin123")

    assert result is not False
    assert result["username"] == "testadmin"
    assert result["role"] == "admin"


# Test 4: Invalid admin password
def test_invalid_admin_password(test_database):

    result = auth.admin_login("testadmin", "wrongpassword")

    assert result is False


# Test 5: User cannot log in as admin
def test_user_cannot_login_as_admin(test_database):

    result = auth.admin_login("testuser", "user123")

    assert result is False


# Test 6: Empty username and password
def test_empty_login_details():

    result = auth.user_login("", "")

    assert result is False


# Test 7: Username with extra spaces and uppercase
def test_username_format(test_database):

    result = auth.user_login(" TESTUSER ", "user123")

    assert result is not False
    assert result["username"] == "testuser"
