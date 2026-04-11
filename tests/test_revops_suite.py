import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

from app.main import app
from app.db.database import Base, get_db

# Use an in-memory test database or a specific SQLite file for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///./revops_test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    # Setup: Create tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    # Teardown: Remove test db file
    if os.path.exists("./revops_test.db"):
        os.remove("./revops_test.db")

def test_root_is_html():
    """Verify the root serves the React HTML index."""
    response = client.get("/")
    assert response.status_code == 200
    assert "<div id=\"root\">" in response.text

def test_register_and_login():
    """Verify registration and subsequent login flow."""
    email = "qa_test@revops.ai"
    password = "SecurePassword123!"
    
    # 1. Register
    reg_response = client.post(
        "/auth/register",
        json={"email": email, "password": password, "role": "admin"}
    )
    assert reg_response.status_code == 200
    reg_data = reg_response.json()
    assert "access_token" in reg_data

    # 2. Login
    login_response = client.post(
        "/auth/login",
        data={"username": email, "password": password}
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    assert login_data["token_type"] == "bearer"

def test_prediction_endpoint():
    """Verify ML inference endpoint reliability."""
    response = client.post(
        "/api/predict",
        json={"billed_amount": 5000, "service_date": "2026-03-29"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "predicted_payment_date" in data
    assert "confidence_score" in data
