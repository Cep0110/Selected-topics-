import os
import re
import secrets
import sqlite3

from flask import Flask, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash

from database import init_db, close_db, get_db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "students.db"),
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=False
    )

    if test_config:
        app.config.update(test_config)

    with app.app_context():
        init_db()

    app.teardown_appcontext(close_db)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "healthy"}), 200

    @app.post("/api/students/register")
    def register_student():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "A JSON request body is required"}), 400

        student_id = data.get("student_id")
        full_name = data.get("full_name")
        email = data.get("email")
        password = data.get("password")

        if not all(isinstance(value, str) for value in
                   [student_id, full_name, email, password]):
            return jsonify({"error": "All fields must be provided as text"}), 400

        student_id = student_id.strip()
        full_name = full_name.strip()
        email = email.strip().lower()

        if not student_id or not full_name or not email or not password:
            return jsonify({"error": "All fields are required"}), 400

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return jsonify({"error": "Enter a valid email address"}), 400

        if len(password) < 8:
            return jsonify({
                "error": "Password must contain at least 8 characters"
            }), 400

        password_hash = generate_password_hash(password)
        db = get_db()

        try:
            cursor = db.execute(
                """
                INSERT INTO students
                    (student_id, full_name, email, password_hash)
                VALUES (?, ?, ?, ?)
                """,
                (student_id, full_name, email, password_hash)
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            return jsonify({
                "error": "Student ID or email address already exists"
            }), 409

        return jsonify({
            "message": "Student registered successfully",
            "student": {
                "id": cursor.lastrowid,
                "student_id": student_id,
                "full_name": full_name,
                "email": email
            }
        }), 201

    @app.post("/api/auth/login")
    def login():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "A JSON request body is required"}), 400

        student_id = data.get("student_id")
        password = data.get("password")

        if not isinstance(student_id, str) or not isinstance(password, str):
            return jsonify({"error": "Student ID and password are required"}), 400

        student_id = student_id.strip()

        if not student_id or not password:
            return jsonify({"error": "Student ID and password are required"}), 400

        db = get_db()

        student = db.execute(
            """
            SELECT id, student_id, full_name, email, password_hash
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

        if student is None or not check_password_hash(
            student["password_hash"], password
        ):
            return jsonify({"error": "Invalid student ID or password"}), 401

        session.clear()
        session["student_id"] = student["student_id"]

        return jsonify({
            "message": "Login successful",
            "student": {
                "student_id": student["student_id"],
                "full_name": student["full_name"],
                "email": student["email"]
            }
        }), 200

    @app.get("/api/auth/me")
    def current_student():
        student_id = session.get("student_id")

        if not student_id:
            return jsonify({"error": "Authentication required"}), 401

        student = get_db().execute(
            """
            SELECT student_id, full_name, email
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

        if student is None:
            session.clear()
            return jsonify({"error": "Student account not found"}), 401

        return jsonify({
            "student": {
                "student_id": student["student_id"],
                "full_name": student["full_name"],
                "email": student["email"]
            }
        }), 200

    @app.post("/api/auth/logout")
    def logout():
        session.clear()
        return jsonify({"message": "Logout successful"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
