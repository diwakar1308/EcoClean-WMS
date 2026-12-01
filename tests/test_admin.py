
import sqlite3
import csv
import io
import pytest

import admin


# Create a temporary database for testing
@pytest.fixture
def test_db(tmp_path, monkeypatch):

    database_path = tmp_path / "test_admin.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    # Create a fresh database connection whenever required
    def create_test_connection():
        new_connection = sqlite3.connect(database_path)
        new_connection.row_factory = sqlite3.Row
        return new_connection

    monkeypatch.setattr(
        admin,
        "get_connection",
        create_test_connection
    )

    test_connection = create_test_connection()

    yield test_connection

    test_connection.close()


# Helper function to insert test complaints
def add_test_complaint(
    connection,
    username,
    category,
    location,
    description,
    status,
    created_at
):

    connection.execute("""
        INSERT INTO complaints
        (username, category, location, description, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        username,
        category,
        location,
        description,
        status,
        created_at
    ))

    connection.commit()


# Test 1: Retrieve all complaints
def test_get_all_complaints(test_db):

    add_test_complaint(
        test_db,
        "diwakar",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near road",
        "Pending",
        "2026-12-01 10:00:00"
    )

    add_test_complaint(
        test_db,
        "dhiya",
        "Food Waste",
        "Tambaram",
        "Food waste near park",
        "Resolved",
        "2026-12-01 11:00:00"
    )

    result = admin.get_all_complaints()

    assert len(result) == 2
    assert result[0]["username"] == "dhiya"
    assert result[1]["username"] == "diwakar"


# Test 2: Dashboard statistics
def test_get_dashboard_statistics(test_db):

    add_test_complaint(
        test_db, "user1", "Plastic Waste", "Chennai",
        "Plastic waste", "Pending", "2026-12-01 10:00:00"
    )

    add_test_complaint(
        test_db, "user2", "Food Waste", "Tambaram",
        "Food waste", "In Progress", "2026-12-01 11:00:00"
    )

    add_test_complaint(
        test_db, "user3", "Paper Waste", "Chennai",
        "Paper waste", "Resolved", "2026-12-01 12:00:00"
    )

    add_test_complaint(
        test_db, "user4", "Plastic Waste", "Velachery",
        "Plastic waste", "Resolved", "2026-12-01 13:00:00"
    )

    result = admin.get_dashboard_statistics()

    assert result["total"] == 4
    assert result["pending"] == 1
    assert result["in_progress"] == 1
    assert result["resolved"] == 2
    assert result["resolution_rate"] == 50.0


# Test 3: Dashboard statistics when there are no complaints
def test_empty_dashboard_statistics(test_db):

    result = admin.get_dashboard_statistics()

    assert result["total"] == 0
    assert result["pending"] == 0
    assert result["in_progress"] == 0
    assert result["resolved"] == 0
    assert result["resolution_rate"] == 0


# Test 4: Area-wise unresolved complaint report
def test_get_area_wise_report(test_db):

    add_test_complaint(
        test_db, "user1", "Plastic Waste", "Chennai",
        "Plastic waste", "Pending", "2026-12-01 10:00:00"
    )

    add_test_complaint(
        test_db, "user2", "Food Waste", "Chennai",
        "Food waste", "In Progress", "2026-12-01 11:00:00"
    )

    add_test_complaint(
        test_db, "user3", "Paper Waste", "Tambaram",
        "Paper waste", "Pending", "2026-12-01 12:00:00"
    )

    add_test_complaint(
        test_db, "user4", "Plastic Waste", "Velachery",
        "Plastic waste", "Resolved", "2026-12-01 13:00:00"
    )

    result = admin.get_area_wise_report()

    assert len(result) == 2
    assert result[0]["location"] == "Chennai"
    assert result[0]["complaint_count"] == 2
    assert result[1]["location"] == "Tambaram"
    assert result[1]["complaint_count"] == 1


# Test 5: Waste category statistics
def test_get_category_statistics(test_db):

    add_test_complaint(
        test_db, "user1", "Plastic Waste", "Chennai",
        "Plastic waste", "Pending", "2026-12-01 10:00:00"
    )

    add_test_complaint(
        test_db, "user2", "Plastic Waste", "Tambaram",
        "Plastic waste", "Resolved", "2026-12-01 11:00:00"
    )

    add_test_complaint(
        test_db, "user3", "Food Waste", "Chennai",
        "Food waste", "Pending", "2026-12-01 12:00:00"
    )

    result = admin.get_category_statistics()

    assert len(result) == 2
    assert result[0]["category"] == "Plastic Waste"
    assert result[0]["complaint_count"] == 2
    assert result[1]["category"] == "Food Waste"
    assert result[1]["complaint_count"] == 1


# Test 6: Export complaints as CSV
def test_export_complaints_csv(test_db):

    add_test_complaint(
        test_db,
        "diwakar",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near road",
        "Pending",
        "2026-12-01 10:00:00"
    )

    result = admin.export_complaints_csv()

    csv_reader = csv.reader(io.StringIO(result))
    rows = list(csv_reader)

    assert rows[0] == [
        "Complaint ID",
        "Username",
        "Waste Category",
        "Location",
        "Description",
        "Status",
        "Created At"
    ]

    assert rows[1][1] == "diwakar"
    assert rows[1][2] == "Plastic Waste"
    assert rows[1][3] == "Chennai"
    assert rows[1][5] == "Pending"


# Test 7: Export an empty complaints report
def test_export_empty_complaints_csv(test_db):

    result = admin.export_complaints_csv()

    csv_reader = csv.reader(io.StringIO(result))
    rows = list(csv_reader)

    assert len(rows) == 1
    assert rows[0][0] == "Complaint ID"
