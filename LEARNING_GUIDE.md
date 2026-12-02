# EcoClean WMS: Tiny Learning Guide

## The app in one sentence

EcoClean WMS is a Flask web app where residents report waste issues and administrators manage complaints and collection schedules; SQLite stores the records and Jinja templates display them.

## Follow one request

Example: a resident submits a complaint.

```text
Browser form
  -> POST /complaints in app.py
  -> session role check (must be a user)
  -> module1.register_complaint(...)
  -> database.get_connection() and SQLite INSERT
  -> redirect back to /complaints
  -> GET loads complaints and renders templates/module1.html
```

Try tracing the matching route in `app.py`, then compare the validation and SQL in `module1.py`. The browser form is in `templates/module1.html`.

## What each file does

- `app.py` — Flask setup, URL routes, form handling, role checks, redirects, and template data.
- `auth.py` — default demo accounts, password hashing/checking, and role-specific login helpers.
- `database.py` — SQLite connection and creation of the `users`, `complaints`, and `schedules` tables.
- `module1.py` — complaint validation, insertion, lookup, and status updates.
- `schedules.py` — collection schedule validation, insertion, lookup, and status updates.
- `admin.py` — complaint summaries, dashboard statistics, and CSV generation.
- `templates/` — Jinja HTML pages; most pages extend `base.html`.
- `tests/` — pytest tests for route behavior and helper functions.

## Useful keywords

| Keyword | Meaning here |
| --- | --- |
| Route | URL-to-Python function mapping, declared with `@app.route`. |
| Request | Incoming browser action; form values are read from `request.form`. |
| Session | Browser-associated login state, such as `session["role"]`. |
| Authorization | Role checks that decide which routes/actions a user may use. |
| Helper / service function | A function such as `register_complaint` that applies rules and performs an operation outside the route. |
| Validation | Checking submitted values before storing them; invalid values raise `ValueError`. |
| SQLite | File-based relational database used by this project. |
| SQL parameter | `?` placeholder passed values separately to SQL, e.g. `WHERE id = ?`. |
| Jinja | Template language used to insert data and reuse HTML layouts. |
| Redirect | Response that sends the browser to another URL after an action. |
| Fixture | Reusable test setup, such as the Flask `client` in `tests/test_app.py`. |
| Monkeypatch | Test technique to temporarily replace a function with a controlled fake. |

## A short reading path

1. Read `app.py` from the imports through `home()` to see how Flask is wired.
2. Read `module1()` in `app.py`; note the role check, `GET`/`POST` split, and call to `register_complaint`.
3. Read `register_complaint()` in `module1.py`; follow validation, SQL insert, commit, and cleanup.
4. Read the complaint form and list in `templates/module1.html`.
5. Find the matching route tests in `tests/test_app.py`, then the data validation tests in `tests/test_module1.py`.

## Tiny practice task

Add one validation rule to `register_complaint()` (for example, limit descriptions to 500 characters). Write a focused test in `tests/test_module1.py` that proves an overlong description is rejected. Follow the existing `ValueError` pattern so the route can display the message to the user.

## Two details to keep in mind

- `app.py` initializes the database and demo accounts as soon as the module is imported. This is convenient for a small demo, but tests that import the app also trigger initialization.
- `database.py` uses the relative path `data/ecoclean.db`, so the working directory affects where the database file is created.
