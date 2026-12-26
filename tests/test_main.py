
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# ==========================================
# TEST DATABASE CONFIGURATION
# ==========================================

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# ==========================================
# TEST FIXTURE
# ==========================================

@pytest.fixture
def client():

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():

        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    Base.metadata.drop_all(bind=test_engine)


# ==========================================
# AUTHENTICATION HELPER
# ==========================================

def get_admin_token(client):

    response = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "Admin@123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


# ==========================================
# TEST 1: HOME API
# ==========================================

def test_home_api(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


# ==========================================
# TEST 2: HEALTH CHECK
# ==========================================

def test_health_check(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# ==========================================
# TEST 3: GET FAQs
# ==========================================

def test_get_faqs(client):

    response = client.get("/api/public/faqs")

    assert response.status_code == 200
    assert response.json()["total"] == 3


# ==========================================
# TEST 4: GET CATEGORIES
# ==========================================

def test_get_categories(client):

    response = client.get("/api/public/categories")

    assert response.status_code == 200
    assert response.json()["total"] == 4


# ==========================================
# TEST 5: LOGIN SUCCESS
# ==========================================

def test_login_success(client):

    response = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "Admin@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


# ==========================================
# TEST 6: LOGIN FAILURE
# ==========================================

def test_login_failure(client):

    response = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


# ==========================================
# TEST 7: GET PROFILE
# ==========================================

def test_get_profile(client):

    token = get_admin_token(client)

    response = client.get(
        "/api/auth/profile",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["username"] == "admin"


# ==========================================
# TEST 8: CREATE SUPPORT TICKET
# ==========================================

def test_create_ticket(client):

    token = get_admin_token(client)

    response = client.post(
        "/api/auth/tickets",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Pytest ticket",
            "description": "Testing ticket creation using pytest.",
            "category": "Software",
            "priority": "High"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["ticket"]["title"] == "Pytest ticket"
    assert data["ticket"]["priority"] == "High"
    assert data["ticket"]["status"] == "Open"


# ==========================================
# TEST 9: GET USER TICKETS
# ==========================================

def test_get_my_tickets(client):

    token = get_admin_token(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    client.post(
        "/api/auth/tickets",
        headers=headers,
        json={
            "title": "Ticket retrieval test",
            "description": "Testing retrieval of support tickets.",
            "category": "Software",
            "priority": "Medium"
        }
    )

    response = client.get(
        "/api/auth/tickets",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


# ==========================================
# TEST 10: GET SPECIFIC TICKET
# ==========================================

def test_get_specific_ticket(client):

    token = get_admin_token(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    create_response = client.post(
        "/api/auth/tickets",
        headers=headers,
        json={
            "title": "Specific ticket test",
            "description": "Testing retrieval of a specific ticket.",
            "category": "Hardware",
            "priority": "Low"
        }
    )

    ticket_id = create_response.json()["ticket"]["ticket_id"]

    response = client.get(
        f"/api/auth/tickets/{ticket_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["ticket_id"] == ticket_id


# ==========================================
# TEST 11: TICKET NOT FOUND
# ==========================================

def test_ticket_not_found(client):

    token = get_admin_token(client)

    response = client.get(
        "/api/auth/tickets/999999",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 404


# ==========================================
# TEST 12: INVALID TICKET DATA
# ==========================================

def test_invalid_ticket_data(client):

    token = get_admin_token(client)

    response = client.post(
        "/api/auth/tickets",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "AB",
            "description": "Test",
            "category": "Software",
            "priority": "Medium"
        }
    )

    assert response.status_code == 422

# ==========================================
# TEST 13: USER AUTHORIZATION
# ==========================================

def test_user_cannot_access_another_users_ticket(client):

    # Login as admin
    admin_token = get_admin_token(client)

    admin_headers = {
        "Authorization": f"Bearer {admin_token}"
    }

    # Admin creates a ticket
    create_response = client.post(
        "/api/auth/tickets",
        headers=admin_headers,
        json={
            "title": "Admin private ticket",
            "description": "This ticket belongs to admin.",
            "category": "Software",
            "priority": "High"
        }
    )

    assert create_response.status_code == 201

    ticket_id = create_response.json()["ticket"]["ticket_id"]

    # Login as employee
    employee_login = client.post(
        "/api/auth/login",
        json={
            "username": "employee",
            "password": "Employee@123"
        }
    )

    assert employee_login.status_code == 200

    employee_token = employee_login.json()["access_token"]

    employee_headers = {
        "Authorization": f"Bearer {employee_token}"
    }

    # Employee attempts to access admin's ticket
    response = client.get(
        f"/api/auth/tickets/{ticket_id}",
        headers=employee_headers
    )

    assert response.status_code == 404

    # Employee should not see admin's ticket in their list
    tickets_response = client.get(
        "/api/auth/tickets",
        headers=employee_headers
    )

    assert tickets_response.status_code == 200
    assert tickets_response.json()["total"] == 0
