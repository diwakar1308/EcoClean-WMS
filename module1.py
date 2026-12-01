
from database import get_connection


# Available complaint categories
WASTE_CATEGORIES = [
    "Plastic Waste",
    "Food Waste",
    "Paper Waste",
    "Electronic Waste",
    "Construction Waste",
    "Other"
]


# Register a new complaint
def register_complaint(username, category, location, description):

    if not username or not category or not location or not description:
        raise ValueError("All complaint fields are required.")

    if category not in WASTE_CATEGORIES:
        raise ValueError("Invalid waste category.")

    if len(location.strip()) < 2:
        raise ValueError("Please enter a valid location.")

    if len(description.strip()) < 5:
        raise ValueError("Description must contain at least 5 characters.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO complaints
            (username, category, location, description)
            VALUES (?, ?, ?, ?)
        """, (
            username.strip(),
            category,
            location.strip(),
            description.strip()
        ))

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Retrieve complaints submitted by a particular user
def get_user_complaints(username):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM complaints
            WHERE username = ?
            ORDER BY created_at DESC
        """, (username,))

        complaints = cursor.fetchall()

        return [dict(complaint) for complaint in complaints]

    finally:
        connection.close()


# Update complaint status
def update_complaint_status(complaint_id, status):

    allowed_statuses = ["Pending", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        raise ValueError("Invalid complaint status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE complaints
            SET status = ?
            WHERE id = ?
        """, (status, complaint_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
