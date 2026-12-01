
from database import get_connection


# Available waste types
WASTE_TYPES = [
    "Plastic Waste",
    "Food Waste",
    "Paper Waste",
    "Electronic Waste",
    "General Waste",
    "Other"
]


# Add a new collection schedule
def add_schedule(area, waste_type, collection_date, collection_time):

    if not area or not waste_type or not collection_date or not collection_time:
        raise ValueError("All schedule fields are required.")

    if waste_type not in WASTE_TYPES:
        raise ValueError("Invalid waste type.")

    if len(area.strip()) < 2:
        raise ValueError("Please enter a valid area.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO schedules
            (area, waste_type, collection_date, collection_time)
            VALUES (?, ?, ?, ?)
        """, (
            area.strip(),
            waste_type,
            collection_date,
            collection_time
        ))

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Retrieve all collection schedules
def get_all_schedules():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM schedules
            ORDER BY collection_date ASC, collection_time ASC
        """)

        schedules = cursor.fetchall()

        return [dict(schedule) for schedule in schedules]

    finally:
        connection.close()


# Update a collection schedule status
def update_schedule_status(schedule_id, status):

    allowed_statuses = [
        "Scheduled",
        "In Progress",
        "Completed",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid schedule status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE schedules
            SET status = ?
            WHERE id = ?
        """, (status, schedule_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
