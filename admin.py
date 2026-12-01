
import csv
import io

from database import get_connection


# Retrieve all complaints
def get_all_complaints():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM complaints
            ORDER BY created_at DESC
        """)

        complaints = cursor.fetchall()

        return [dict(complaint) for complaint in complaints]

    finally:
        connection.close()


# Generate dashboard statistics
def get_dashboard_statistics():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM complaints")
        total_complaints = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM complaints
            WHERE status = 'Pending'
        """)
        pending_complaints = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM complaints
            WHERE status = 'In Progress'
        """)
        in_progress_complaints = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM complaints
            WHERE status = 'Resolved'
        """)
        resolved_complaints = cursor.fetchone()[0]

        if total_complaints > 0:
            resolution_rate = round(
                (resolved_complaints / total_complaints) * 100, 2
            )
        else:
            resolution_rate = 0

        return {
            "total": total_complaints,
            "pending": pending_complaints,
            "in_progress": in_progress_complaints,
            "resolved": resolved_complaints,
            "resolution_rate": resolution_rate
        }

    finally:
        connection.close()


# Generate area-wise unresolved complaint report
def get_area_wise_report():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT location, COUNT(*) AS complaint_count
            FROM complaints
            WHERE status != 'Resolved'
            GROUP BY location
            ORDER BY complaint_count DESC
        """)

        results = cursor.fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


# Generate waste category statistics
def get_category_statistics():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT category, COUNT(*) AS complaint_count
            FROM complaints
            GROUP BY category
            ORDER BY complaint_count DESC
        """)

        results = cursor.fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


# Export complaints as CSV
def export_complaints_csv():

    complaints = get_all_complaints()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Complaint ID",
        "Username",
        "Waste Category",
        "Location",
        "Description",
        "Status",
        "Created At"
    ])

    for complaint in complaints:
        writer.writerow([
            complaint["id"],
            complaint["username"],
            complaint["category"],
            complaint["location"],
            complaint["description"],
            complaint["status"],
            complaint["created_at"]
        ])

    return output.getvalue()
