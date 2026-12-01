
import sqlite3
import pytest

import schedules


# Create a temporary database for testing
@pytest.fixture
def test_db(tmp_path, monkeypatch):

    database_path = tmp_path / "test_schedules.db"

    # Create the schedules table
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            area TEXT NOT NULL,
            waste_type TEXT NOT NULL,
            collection_date TEXT NOT NULL,
            collection_time TEXT NOT NULL,
            status TEXT DEFAULT 'Scheduled'
        )
    """)

    connection.commit()
    connection.close()

    # Create a fresh connection whenever required
    def create_test_connection():
        new_connection = sqlite3.connect(database_path)
        new_connection.row_factory = sqlite3.Row
        return new_connection

    monkeypatch.setattr(
        schedules,
        "get_connection",
        create_test_connection
    )

    # Connection used to check test results
    test_connection = create_test_connection()

    yield test_connection

    test_connection.close()


# Test 1: Add a valid collection schedule
def test_add_schedule(test_db):

    schedule_id = schedules.add_schedule(
        "Chennai",
        "Plastic Waste",
        "2026-12-10",
        "09:00"
    )

    assert schedule_id == 1

    result = test_db.execute(
        "SELECT * FROM schedules WHERE id = ?",
        (schedule_id,)
    ).fetchone()

    assert result["area"] == "Chennai"
    assert result["waste_type"] == "Plastic Waste"
    assert result["status"] == "Scheduled"


# Test 2: Reject an invalid waste type
def test_invalid_waste_type(test_db):

    with pytest.raises(ValueError):
        schedules.add_schedule(
            "Chennai",
            "Medical Waste",
            "2026-12-10",
            "09:00"
        )


# Test 3: Reject empty schedule fields
def test_empty_schedule_fields(test_db):

    with pytest.raises(ValueError):
        schedules.add_schedule(
            "",
            "Plastic Waste",
            "2026-12-10",
            "09:00"
        )


# Test 4: Reject an area that is too short
def test_short_area(test_db):

    with pytest.raises(ValueError):
        schedules.add_schedule(
            "A",
            "Plastic Waste",
            "2026-12-10",
            "09:00"
        )


# Test 5: Retrieve all schedules
def test_get_all_schedules(test_db):

    schedules.add_schedule(
        "Area B",
        "Food Waste",
        "2026-12-12",
        "10:00"
    )

    schedules.add_schedule(
        "Area A",
        "Plastic Waste",
        "2026-12-10",
        "09:00"
    )

    result = schedules.get_all_schedules()

    assert len(result) == 2
    assert result[0]["area"] == "Area A"
    assert result[1]["area"] == "Area B"


# Test 6: Update a schedule status
def test_update_schedule_status(test_db):

    schedule_id = schedules.add_schedule(
        "Chennai",
        "Paper Waste",
        "2026-12-10",
        "09:00"
    )

    result = schedules.update_schedule_status(
        schedule_id,
        "Completed"
    )

    assert result is True

    updated = test_db.execute(
        "SELECT status FROM schedules WHERE id = ?",
        (schedule_id,)
    ).fetchone()

    assert updated["status"] == "Completed"


# Test 7: Reject an invalid schedule status
def test_invalid_schedule_status(test_db):

    with pytest.raises(ValueError):
        schedules.update_schedule_status(
            1,
            "Finished"
        )


# Test 8: Return False for a schedule that does not exist
def test_nonexistent_schedule(test_db):

    result = schedules.update_schedule_status(
        999,
        "Completed"
    )

    assert result is False
