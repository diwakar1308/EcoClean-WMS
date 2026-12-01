
import pytest
import app as app_module


@pytest.fixture
def client(monkeypatch):

    app_module.app.config["TESTING"] = True
    app_module.app.config["SECRET_KEY"] = "test-secret"

    # Avoid needing actual HTML templates during route tests
    monkeypatch.setattr(
        app_module,
        "render_template",
        lambda template, **kwargs: template
    )

    with app_module.app.test_client() as client:
        yield client


# Test 1: Home page
def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"login_choice.html" in response.data


# Test 2: User login page
def test_user_login_page(client):
    response = client.get("/user-login")
    assert response.status_code == 200
    assert b"user_login.html" in response.data


# Test 3: Admin login page
def test_admin_login_page(client):
    response = client.get("/admin-login")
    assert response.status_code == 200
    assert b"admin_login.html" in response.data


# Test 4: Successful user login
def test_successful_user_login(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "user_login",
        lambda username, password: {
            "id": 1,
            "username": "diwakar",
            "role": "user"
        }
    )

    response = client.post(
        "/user-login",
        data={"username": "diwakar", "password": "test123"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/user-dashboard")

    with client.session_transaction() as session:
        assert session["username"] == "diwakar"
        assert session["role"] == "user"


# Test 5: Failed user login
def test_failed_user_login(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "user_login",
        lambda username, password: False
    )

    response = client.post(
        "/user-login",
        data={"username": "wrong", "password": "wrong"}
    )

    assert response.status_code == 200
    assert b"user_login.html" in response.data


# Test 6: Successful admin login
def test_successful_admin_login(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "admin_login",
        lambda username, password: {
            "id": 1,
            "username": "admin",
            "role": "admin"
        }
    )

    response = client.post(
        "/admin-login",
        data={"username": "admin", "password": "test123"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/admin-dashboard")

    with client.session_transaction() as session:
        assert session["role"] == "admin"


# Test 7: User cannot access admin dashboard
def test_user_cannot_access_admin_dashboard(client):

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.get("/admin-dashboard")

    assert response.status_code == 302
    assert response.location.endswith("/admin-login")


# Test 8: Admin cannot access user dashboard
def test_admin_cannot_access_user_dashboard(client):

    with client.session_transaction() as session:
        session["username"] = "admin"
        session["role"] = "admin"

    response = client.get("/user-dashboard")

    assert response.status_code == 302
    assert response.location.endswith("/user-login")


# Test 9: User can access complaint page
def test_user_complaint_page(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "get_user_complaints",
        lambda username: []
    )

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.get("/complaints")

    assert response.status_code == 200
    assert b"module1.html" in response.data


# Test 10: User can view collection schedules
def test_user_can_view_schedules(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "get_all_schedules",
        lambda: []
    )

    monkeypatch.setattr(
        app_module,
        "get_user_complaints",
        lambda username: []
    )

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.get("/schedules")

    assert response.status_code == 200
    assert b"schedules.html" in response.data


# Test 11: User cannot add collection schedules
def test_user_cannot_add_schedule(client, monkeypatch):

    def should_not_add(*args):
        pytest.fail("User should not be able to add schedules")

    monkeypatch.setattr(
        app_module,
        "add_schedule",
        should_not_add
    )

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.post(
        "/schedules",
        data={
            "area": "Chennai",
            "waste_type": "Plastic Waste",
            "collection_date": "2026-12-10",
            "collection_time": "09:00"
        }
    )

    assert response.status_code == 302


# Test 12: Admin can access admin dashboard
def test_admin_dashboard(client, monkeypatch):

    monkeypatch.setattr(app_module, "get_all_complaints", lambda: [])
    monkeypatch.setattr(
        app_module,
        "get_dashboard_statistics",
        lambda: {"total": 0}
    )
    monkeypatch.setattr(app_module, "get_area_wise_report", lambda: [])
    monkeypatch.setattr(app_module, "get_category_statistics", lambda: [])

    with client.session_transaction() as session:
        session["username"] = "admin"
        session["role"] = "admin"

    response = client.get("/admin-dashboard")

    assert response.status_code == 200
    assert b"admin.html" in response.data


# Test 13: User cannot download admin report
def test_user_cannot_export_report(client):

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.get("/export-report")

    assert response.status_code == 302
    assert response.location.endswith("/")


# Test 14: Admin can download CSV report
def test_admin_can_export_report(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "export_complaints_csv",
        lambda: "ID,Username\n1,diwakar"
    )

    with client.session_transaction() as session:
        session["username"] = "admin"
        session["role"] = "admin"

    response = client.get("/export-report")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert b"diwakar" in response.data


# Test 15: Logout
def test_logout(client):

    with client.session_transaction() as session:
        session["username"] = "diwakar"
        session["role"] = "user"

    response = client.post("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/")

    with client.session_transaction() as session:
        assert "username" not in session
        assert "role" not in session
