
import sqlite3
import pytest

import module1


# Create a temporary database for testing
@pytest.fixture
def test_database(tmp_path, monkeypatch):

    database_path = tmp_path / "test_complaints.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            category TEXT,
            location TEXT,
            description TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    def get_test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        module1,
        "get_connection",
        get_test_connection
    )


# Test 1: Register a valid complaint
def test_register_complaint(test_database):

    complaint_id = module1.register_complaint(
        "testuser",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near the park"
    )

    assert complaint_id > 0


# Test 2: Reject an invalid waste category
def test_invalid_waste_category(test_database):

    with pytest.raises(ValueError):
        module1.register_complaint(
            "testuser",
            "Invalid Waste",
            "Chennai",
            "Waste found near the park"
        )


# Test 3: Reject empty complaint details
def test_empty_complaint_fields(test_database):

    with pytest.raises(ValueError):
        module1.register_complaint(
            "",
            "Plastic Waste",
            "Chennai",
            "Waste found near the park"
        )


# Test 4: Reject a short location
def test_invalid_location(test_database):

    with pytest.raises(ValueError):
        module1.register_complaint(
            "testuser",
            "Plastic Waste",
            "A",
            "Waste found near the park"
        )


# Test 5: Reject a short description
def test_invalid_description(test_database):

    with pytest.raises(ValueError):
        module1.register_complaint(
            "testuser",
            "Plastic Waste",
            "Chennai",
            "Bad"
        )


# Test 6: Retrieve complaints of a particular user
def test_get_user_complaints(test_database):

    module1.register_complaint(
        "testuser",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near the park"
    )

    complaints = module1.get_user_complaints("testuser")

    assert len(complaints) == 1
    assert complaints[0]["username"] == "testuser"


# Test 7: User cannot see another user's complaints
def test_user_complaint_privacy(test_database):

    module1.register_complaint(
        "user1",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near the park"
    )

    module1.register_complaint(
        "user2",
        "Food Waste",
        "Tambaram",
        "Food waste near the market"
    )

    complaints = module1.get_user_complaints("user1")

    assert len(complaints) == 1
    assert complaints[0]["username"] == "user1"


# Test 8: Update complaint status
def test_update_complaint_status(test_database):

    complaint_id = module1.register_complaint(
        "testuser",
        "Plastic Waste",
        "Chennai",
        "Plastic waste near the park"
    )

    result = module1.update_complaint_status(
        complaint_id,
        "Resolved"
    )

    assert result is True

    complaints = module1.get_user_complaints("testuser")

    assert complaints[0]["status"] == "Resolved"


# Test 9: Reject an invalid complaint status
def test_invalid_complaint_status(test_database):

    with pytest.raises(ValueError):
        module1.update_complaint_status(1, "Completed")


# Test 10: Update a complaint that does not exist
def test_nonexistent_complaint(test_database):

    result = module1.update_complaint_status(
        999,
        "Resolved"
    )

    assert result is False
