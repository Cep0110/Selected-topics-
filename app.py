import os
import re
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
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
        full_name = " ".join(full_name.split())
        email = email.strip().lower()

        if not student_id or not full_name or not email or not password:
            return jsonify({"error": "All fields are required"}), 400

        if not re.fullmatch(r"[A-Za-z0-9-]{3,20}", student_id):
            return jsonify({
                "error": "Student ID must be 3-20 characters and contain only letters, numbers, or hyphens"
            }), 400

        if (
            len(full_name) < 2
            or len(full_name) > 100
            or not re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", full_name)
        ):
            return jsonify({
                "error": "Enter a valid full name (2-100 characters)"
            }), 400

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


    @app.post("/api/auth/request-password-reset")
    def request_password_reset():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request"}), 400

        student_id = data.get("student_id")
        if not isinstance(student_id, str) or not student_id.strip():
            return jsonify({"error": "Student ID is required"}), 400

        student_id = student_id.strip()
        db = get_db()

        student = db.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        ).fetchone()

        response = {
            "message": "If the account exists, a reset token has been generated."
        }

        if student:
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            expires_at = (
                datetime.now(timezone.utc) + timedelta(minutes=15)
            ).isoformat()

            db.execute("""
                INSERT INTO password_reset_tokens
                (token_hash, student_id, expires_at)
                VALUES (?, ?, ?)
            """, (token_hash, student_id, expires_at))
            db.commit()

            # Development demonstration only.
            # Production systems should deliver this token by verified email.
            response["reset_token"] = token

        return jsonify(response), 200

    @app.post("/api/auth/reset-password")
    def reset_password():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request"}), 400

        student_id = data.get("student_id")
        token = data.get("token")
        new_password = data.get("new_password")

        if not all(
            isinstance(value, str) and value.strip()
            for value in (student_id, token, new_password)
        ):
            return jsonify({"error": "All fields are required"}), 400

        if len(new_password) < 8:
            return jsonify({
                "error": "Password must be at least 8 characters"
            }), 400

        student_id = student_id.strip()
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        db = get_db()

        reset_record = db.execute("""
            SELECT token_hash
            FROM password_reset_tokens
            WHERE token_hash = ?
              AND student_id = ?
              AND expires_at > ?
              AND used = 0
        """, (token_hash, student_id, now)).fetchone()

        if not reset_record:
            return jsonify({
                "error": "Invalid, expired, or already-used reset token"
            }), 400

        password_hash = generate_password_hash(new_password)

        db.execute("""
            UPDATE students
            SET password_hash = ?
            WHERE student_id = ?
        """, (password_hash, student_id))

        db.execute("""
            UPDATE password_reset_tokens
            SET used = 1
            WHERE token_hash = ?
        """, (token_hash,))

        db.commit()

        return jsonify({"message": "Password reset successfully"}), 200


    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
