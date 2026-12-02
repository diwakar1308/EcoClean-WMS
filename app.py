from module1 import (
    register_complaint,
    get_user_complaints,
    WASTE_CATEGORIES
)
from schedules import (
    add_schedule,
    get_all_schedules,
    update_schedule_status,
    WASTE_TYPES
)
from admin import (
    get_all_complaints,
    get_dashboard_statistics,
    get_area_wise_report,
    get_category_statistics,
    export_complaints_csv
)
from datetime import datetime, timedelta
import os
from module1 import update_complaint_status
from flask import Response
from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import create_tables
from auth import create_default_accounts, user_login, admin_login

app = Flask(__name__)

# Application configuration
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "ecoclean-development-secret-key-change-before-deploying"
)


# Initialize database and default accounts
create_tables()
create_default_accounts()


# Home page
@app.route("/")
def home():
    if session.get("role") == "user":
        return redirect(url_for("user_dashboard"))

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    return render_template("login_choice.html")


# User login page
@app.route("/user-login", methods=["GET", "POST"])
def user_login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        account = user_login(username, password)

        if account:
            session.clear()
            session["user_id"] = account["id"]
            session["username"] = account["username"]
            session["role"] = account["role"]

            flash("Welcome! You have logged in successfully.", "success")
            return redirect(url_for("user_dashboard"))

        flash("Invalid user username or password.", "error")

    return render_template("user_login.html")


# Admin login page
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        account = admin_login(username, password)

        if account:
            session.clear()
            session["user_id"] = account["id"]
            session["username"] = account["username"]
            session["role"] = account["role"]

            flash("Admin login successful.", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin username or password.", "error")

    return render_template("admin_login.html")


# User dashboard
@app.route("/user-dashboard")
def user_dashboard():
    if session.get("role") != "user":
        flash("Please log in as a user first.", "error")
        return redirect(url_for("user_login_page"))

    return render_template("user_dashboard.html")

# My Complaints - User Complaint History

@app.route("/my-complaints")
def my_complaints():

    if session.get("role") != "user":
        flash("Please log in as a user first.", "error")
        return redirect(url_for("user_login_page"))

    complaints = get_user_complaints(session["username"])

    # Convert UTC timestamps into Indian Standard Time
    for complaint in complaints:
        if complaint["created_at"]:
            try:
                utc_time = datetime.strptime(
                    complaint["created_at"],
                    "%Y-%m-%d %H:%M:%S"
                )

                ist_time = utc_time + timedelta(hours=5, minutes=30)

                complaint["created_at_ist"] = ist_time.strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                )

            except ValueError:
                complaint["created_at_ist"] = complaint["created_at"]

    return render_template(
        "my_complaints.html",
        complaints=complaints
    )
# Module 1 - Complaint Management
@app.route("/complaints", methods=["GET", "POST"])
def module1():

    # Only logged-in users can access this page
    if session.get("role") != "user":
        flash("Please log in as a user to access complaints.", "error")
        return redirect(url_for("user_login_page"))

    if request.method == "POST":

        category = request.form.get("category", "")
        location = request.form.get("location", "")
        description = request.form.get("description", "")

        try:
            register_complaint(
                session["username"],
                category,
                location,
                description
            )

            flash("Your complaint has been submitted successfully!", "success")

            return redirect(url_for("module1"))

        except ValueError as error:
            flash(str(error), "error")

        except Exception:
            flash("Something went wrong while submitting your complaint.", "error")

    complaints = get_user_complaints(session["username"])

    return render_template(
        "module1.html",
        categories=WASTE_CATEGORIES,
        complaints=complaints
    )

# Module 2 - Collection Schedule Management

@app.route("/schedules", methods=["GET", "POST"])
def schedules():

    if session.get("role") not in ["user", "admin"]:
        flash("Please log in to view collection schedules.", "error")
        return redirect(url_for("home"))

    if request.method == "POST":

        if session.get("role") != "admin":
            flash("Only administrators can add collection schedules.", "error")
            return redirect(url_for("schedules"))

        area = request.form.get("area", "")
        waste_type = request.form.get("waste_type", "")
        collection_date = request.form.get("collection_date", "")
        collection_time = request.form.get("collection_time", "")

        try:
            add_schedule(
                area,
                waste_type,
                collection_date,
                collection_time
            )

            flash("Collection schedule added successfully!", "success")
            return redirect(url_for("schedules"))

        except ValueError as error:
            flash(str(error), "error")

        except Exception:
            flash("Something went wrong while adding the schedule.", "error")

    all_schedules = get_all_schedules()

    # Get complaints belonging to the logged-in user
    user_complaints = []

    if session.get("role") == "user":
        user_complaints = get_user_complaints(session["username"])

    return render_template(
        "schedules.html",
        schedules=all_schedules,
        waste_types=WASTE_TYPES,
        user_complaints=user_complaints
    )

# Module 3 - Admin Dashboard
@app.route("/admin-dashboard")
def admin_dashboard():

    # Only administrators can access this dashboard
    if session.get("role") != "admin":
        flash("Administrator access required.", "error")
        return redirect(url_for("admin_login_page"))

    complaints = get_all_complaints()
    statistics = get_dashboard_statistics()
    area_reports = get_area_wise_report()
    category_reports = get_category_statistics()

    return render_template(
        "admin.html",
        complaints=complaints,
        statistics=statistics,
        area_reports=area_reports,
        category_reports=category_reports
    )

# Update Collection Schedule Status
@app.route("/update-schedule/<int:schedule_id>", methods=["POST"])
def update_schedule(schedule_id):

    if session.get("role") != "admin":
        flash("Only administrators can update collection schedules.", "error")
        return redirect(url_for("home"))

    status = request.form.get("status", "")

    try:
        updated = update_schedule_status(schedule_id, status)

        if updated:
            flash("Collection schedule status updated successfully!", "success")
        else:
            flash("Collection schedule not found.", "error")

    except ValueError as error:
        flash(str(error), "error")

    except Exception:
        flash("Unable to update collection schedule status.", "error")

    return redirect(url_for("schedules"))


# Update Complaint Status
@app.route("/update-complaint/<int:complaint_id>", methods=["POST"])
def update_complaint(complaint_id):

    if session.get("role") != "admin":
        flash("Only administrators can update complaints.", "error")
        return redirect(url_for("home"))

    status = request.form.get("status", "")

    try:
        updated = update_complaint_status(complaint_id, status)

        if updated:
            flash("Complaint status updated successfully!", "success")
        else:
            flash("Complaint not found.", "error")

    except ValueError as error:
        flash(str(error), "error")

    except Exception:
        flash("Unable to update complaint status.", "error")

    return redirect(url_for("admin_dashboard"))


# Export Complaints as CSV
@app.route("/export-report")
def export_report():

    if session.get("role") != "admin":
        flash("Only administrators can download reports.", "error")
        return redirect(url_for("home"))

    csv_data = export_complaints_csv()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=ecoclean_complaints.csv"
        }
    )
# Logout
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
