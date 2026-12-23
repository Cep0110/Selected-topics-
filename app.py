import os
import re
import sqlite3

from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash

from database import init_db, close_db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "students.db")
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
            return jsonify({"error": "Password must contain at least 8 characters"}), 400

        password_hash = generate_password_hash(password)

        from database import get_db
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

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
