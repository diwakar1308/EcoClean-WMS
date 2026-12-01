
import sqlite3
import pytest

import database


# Create an isolated temporary database for testing
@pytest.fixture
def test_db(tmp_path, monkeypatch):

    database_path = tmp_path / "ecoclean_test.db"

    # Use a separate database for each test
    monkeypatch.setattr(
        database,
        "DATABASE",
        str(database_path)
    )

    monkeypatch.chdir(tmp_path)

    yield database_path


# Test 1: Database connection works
def test_get_connection(test_db):

    connection = database.get_connection()

    assert connection is not None
    assert isinstance(connection, sqlite3.Connection)

    connection.close()


# Test 2: Database uses SQLite row objects
def test_connection_row_factory(test_db):

    connection = database.get_connection()

    assert connection.row_factory == sqlite3.Row

    connection.close()


# Test 3: Create all required database tables
def test_create_tables(test_db):

    database.create_tables()

    connection = database.get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = [row["name"] for row in cursor.fetchall()]

    assert "users" in tables
    assert "complaints" in tables
    assert "schedules" in tables

    connection.close()


# Test 4: Check the users table structure
def test_users_table_columns(test_db):

    database.create_tables()

    connection = database.get_connection()

    cursor = connection.cursor()
    cursor.execute("PRAGMA table_info(users)")

    columns = [row["name"] for row in cursor.fetchall()]

    assert "id" in columns
    assert "username" in columns
    assert "password" in columns
    assert "role" in columns

    connection.close()


# Test 5: Check the complaints table structure
def test_complaints_table_columns(test_db):

    database.create_tables()

    connection = database.get_connection()

    cursor = connection.cursor()
    cursor.execute("PRAGMA table_info(complaints)")

    columns = [row["name"] for row in cursor.fetchall()]

    assert "id" in columns
    assert "username" in columns
    assert "category" in columns
    assert "location" in columns
    assert "description" in columns
    assert "status" in columns
    assert "created_at" in columns

    connection.close()


# Test 6: Check the schedules table structure
def test_schedules_table_columns(test_db):

    database.create_tables()

    connection = database.get_connection()

    cursor = connection.cursor()
    cursor.execute("PRAGMA table_info(schedules)")

    columns = [row["name"] for row in cursor.fetchall()]

    assert "id" in columns
    assert "area" in columns
    assert "waste_type" in columns
    assert "collection_date" in columns
    assert "collection_time" in columns
    assert "status" in columns

    connection.close()


# Test 7: Check default complaint status
def test_default_complaint_status(test_db):

    database.create_tables()

    connection = database.get_connection()

    connection.execute("""
        INSERT INTO complaints
        (username, category, location, description)
        VALUES (?, ?, ?, ?)
    """, (
        "diwakar",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near road"
    ))

    connection.commit()

    result = connection.execute(
        "SELECT status FROM complaints"
    ).fetchone()

    assert result["status"] == "Pending"

    connection.close()


# Test 8: Check default schedule status
def test_default_schedule_status(test_db):

    database.create_tables()

    connection = database.get_connection()

    connection.execute("""
        INSERT INTO schedules
        (area, waste_type, collection_date, collection_time)
        VALUES (?, ?, ?, ?)
    """, (
        "Chennai",
        "Plastic Waste",
        "2026-12-10",
        "09:00"
    ))

    connection.commit()

    result = connection.execute(
        "SELECT status FROM schedules"
    ).fetchone()

    assert result["status"] == "Scheduled"

    connection.close()


# Test 9: Table creation can run multiple times safely
def test_create_tables_multiple_times(test_db):

    database.create_tables()
    database.create_tables()

    connection = database.get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE type = 'table'
        AND name IN ('users', 'complaints', 'schedules')
    """)

    result = cursor.fetchone()[0]

    assert result == 3

    connection.close()
