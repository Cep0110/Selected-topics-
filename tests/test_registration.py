import pytest
from app import create_app


@pytest.fixture()
def client(tmp_path):
    db_path = tmp_path / "test_students.db"

    app = create_app({
        "TESTING": True,
        "DATABASE": str(db_path)
    })

    with app.test_client() as test_client:
        yield test_client


def student_data():
    return {
        "student_id": "ASTU001",
        "full_name": "Abebe Kebede",
        "email": "abebe@example.com",
        "password": "SecurePass123"
    }


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_successful_registration(client):
    response = client.post(
        "/api/students/register",
        json=student_data()
    )

    assert response.status_code == 201
    assert response.json["message"] == "Student registered successfully"
    assert "password" not in response.json["student"]


def test_duplicate_registration(client):
    client.post("/api/students/register", json=student_data())

    response = client.post(
        "/api/students/register",
        json=student_data()
    )

    assert response.status_code == 409


def test_short_password_rejected(client):
    data = student_data()
    data["password"] = "123"

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 400


def test_invalid_email_rejected(client):
    data = student_data()
    data["email"] = "invalid-email"

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 400


def test_successful_login(client):
    client.post("/api/students/register", json=student_data())

    response = client.post(
        "/api/auth/login",
        json={
            "student_id": "ASTU001",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 200
    assert response.json["message"] == "Login successful"


def test_incorrect_password_rejected(client):
    client.post("/api/students/register", json=student_data())

    response = client.post(
        "/api/auth/login",
        json={
            "student_id": "ASTU001",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_unknown_student_rejected(client):
    response = client.post(
        "/api/auth/login",
        json={
            "student_id": "UNKNOWN001",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 401


def test_authenticated_student_session(client):
    client.post("/api/students/register", json=student_data())

    client.post(
        "/api/auth/login",
        json={
            "student_id": "ASTU001",
            "password": "SecurePass123"
        }
    )

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json["student"]["student_id"] == "ASTU001"


def test_logout_ends_session(client):
    client.post("/api/students/register", json=student_data())

    client.post(
        "/api/auth/login",
        json={
            "student_id": "ASTU001",
            "password": "SecurePass123"
        }
    )

    logout_response = client.post("/api/auth/logout")
    profile_response = client.get("/api/auth/me")

    assert logout_response.status_code == 200
    assert profile_response.status_code == 401


def create_student_for_password_reset(client):
    return client.post("/api/students/register", json={
        "student_id": "ASTU100",
        "full_name": "Test Student",
        "email": "reset@example.com",
        "password": "OldPassword123"
    })


def test_password_reset_successful(client):
    create_student_for_password_reset(client)

    response = client.post("/api/auth/request-password-reset", json={
        "student_id": "ASTU100"
    })
    assert response.status_code == 200
    token = response.get_json()["reset_token"]

    reset = client.post("/api/auth/reset-password", json={
        "student_id": "ASTU100",
        "token": token,
        "new_password": "NewPassword123"
    })
    assert reset.status_code == 200

    login = client.post("/api/auth/login", json={
        "student_id": "ASTU100",
        "password": "NewPassword123"
    })
    assert login.status_code == 200


def test_invalid_reset_token_rejected(client):
    create_student_for_password_reset(client)

    response = client.post("/api/auth/reset-password", json={
        "student_id": "ASTU100",
        "token": "invalid-token",
        "new_password": "NewPassword123"
    })
    assert response.status_code == 400


def test_reset_token_cannot_be_reused(client):
    create_student_for_password_reset(client)

    response = client.post("/api/auth/request-password-reset", json={
        "student_id": "ASTU100"
    })
    token = response.get_json()["reset_token"]

    first = client.post("/api/auth/reset-password", json={
        "student_id": "ASTU100",
        "token": token,
        "new_password": "NewPassword123"
    })
    second = client.post("/api/auth/reset-password", json={
        "student_id": "ASTU100",
        "token": token,
        "new_password": "AnotherPassword123"
    })

    assert first.status_code == 200
    assert second.status_code == 400


def test_short_reset_password_rejected(client):
    create_student_for_password_reset(client)

    response = client.post("/api/auth/request-password-reset", json={
        "student_id": "ASTU100"
    })
    token = response.get_json()["reset_token"]

    reset = client.post("/api/auth/reset-password", json={
        "student_id": "ASTU100",
        "token": token,
        "new_password": "short"
    })
    assert reset.status_code == 400



def test_invalid_student_id_rejected(client):
    data = student_data()
    data["student_id"] = "A!"

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 400
    assert "Student ID" in response.json["error"]


def test_student_id_too_long_rejected(client):
    data = student_data()
    data["student_id"] = "A" * 21

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 400


def test_invalid_full_name_rejected(client):
    data = student_data()
    data["full_name"] = "Abebe123"

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 400


def test_full_name_with_hyphen_and_apostrophe_accepted(client):
    data = student_data()
    data["student_id"] = "ASTU002"
    data["full_name"] = "Abebe O'Neil-Kebede"

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 201


def test_extra_spaces_in_full_name_normalized(client):
    data = student_data()
    data["full_name"] = "  Abebe    Kebede  "

    response = client.post("/api/students/register", json=data)

    assert response.status_code == 201
    assert response.json["student"]["full_name"] == "Abebe Kebede"
