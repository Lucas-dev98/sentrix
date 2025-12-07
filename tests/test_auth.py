"""
Unit Tests for Authentication Module
Tests for JWT, password hashing, and auth endpoints
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from backend.main import app
from backend.database.models import User, AuditLog
from backend.database.database import get_db
from backend.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
    create_tokens,
    TokenData
)


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def client():
    """Get test client"""
    return TestClient(app)


@pytest.fixture
def test_user_data():
    """Test user data"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "securepassword123"
    }


@pytest.fixture
def test_user(db: Session, test_user_data):
    """Create test user in database"""
    user = User(
        username=test_user_data["username"],
        email=test_user_data["email"],
        hashed_password=hash_password(test_user_data["password"])
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ============================================================================
# PASSWORD HASHING TESTS
# ============================================================================

def test_hash_password():
    """Test password hashing"""
    password = "mysecretpassword"
    hashed = hash_password(password)
    
    assert hashed != password
    assert len(hashed) > len(password)


def test_verify_password_success():
    """Test password verification with correct password"""
    password = "mysecretpassword"
    hashed = hash_password(password)
    
    assert verify_password(password, hashed) is True


def test_verify_password_failure():
    """Test password verification with wrong password"""
    password = "mysecretpassword"
    wrong_password = "wrongpassword"
    hashed = hash_password(password)
    
    assert verify_password(wrong_password, hashed) is False


def test_hash_password_different_each_time():
    """Test that hashing the same password produces different hashes"""
    password = "mysecretpassword"
    hash1 = hash_password(password)
    hash2 = hash_password(password)
    
    assert hash1 != hash2
    assert verify_password(password, hash1) is True
    assert verify_password(password, hash2) is True


# ============================================================================
# JWT TOKEN TESTS
# ============================================================================

def test_create_access_token():
    """Test creating access token"""
    data = {
        "user_id": 1,
        "email": "test@example.com",
        "username": "testuser"
    }
    token = create_access_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_refresh_token():
    """Test creating refresh token"""
    data = {
        "user_id": 1,
        "email": "test@example.com",
        "username": "testuser"
    }
    token = create_refresh_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_tokens():
    """Test creating both tokens"""
    tokens = create_tokens(1, "test@example.com", "testuser")
    
    assert tokens.access_token is not None
    assert tokens.refresh_token is not None
    assert tokens.token_type == "bearer"
    assert tokens.expires_in > 0


def test_verify_token_valid():
    """Test verifying valid token"""
    data = {
        "user_id": 1,
        "email": "test@example.com",
        "username": "testuser"
    }
    token = create_access_token(data)
    token_data = verify_token(token)
    
    assert token_data is not None
    assert token_data.user_id == 1
    assert token_data.email == "test@example.com"
    assert token_data.username == "testuser"


def test_verify_token_invalid():
    """Test verifying invalid token"""
    token = "invalid.token.here"
    token_data = verify_token(token)
    
    assert token_data is None


def test_verify_token_expired():
    """Test verifying expired token"""
    data = {
        "user_id": 1,
        "email": "test@example.com",
        "username": "testuser"
    }
    # Create token that expires immediately
    token = create_access_token(data, expires_delta=timedelta(seconds=-1))
    token_data = verify_token(token)
    
    assert token_data is None


# ============================================================================
# AUTHENTICATION ENDPOINT TESTS
# ============================================================================

def test_register_success(client, test_user_data):
    """Test successful user registration"""
    response = client.post(
        "/api/auth/register",
        json=test_user_data
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == test_user_data["username"]
    assert data["email"] == test_user_data["email"]
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_username(client, test_user_data, test_user):
    """Test registration with duplicate username"""
    response = client.post(
        "/api/auth/register",
        json=test_user_data
    )
    
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_register_invalid_password(client):
    """Test registration with password too short"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "short"
        }
    )
    
    assert response.status_code == 422  # Validation error


def test_login_success(client, test_user_data, test_user):
    """Test successful login"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"] is not None
    assert data["refresh_token"] is not None
    assert data["token_type"] == "bearer"


def test_login_invalid_email(client):
    """Test login with invalid email"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "somepassword"
        }
    )
    
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_login_invalid_password(client, test_user_data, test_user):
    """Test login with wrong password"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_refresh_token_success(client, test_user_data, test_user):
    """Test token refresh"""
    # First login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    refresh_token = login_response.json()["refresh_token"]
    
    # Refresh
    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"] is not None
    assert data["refresh_token"] is not None


def test_get_me(client, test_user_data, test_user):
    """Test getting current user profile"""
    # Login first
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    token = login_response.json()["access_token"]
    
    # Get profile
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == test_user_data["username"]
    assert data["email"] == test_user_data["email"]


def test_get_me_unauthorized(client):
    """Test getting profile without token"""
    response = client.get("/api/auth/me")
    
    assert response.status_code == 403


def test_change_password_success(client, test_user_data, test_user):
    """Test changing password"""
    # Login first
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    token = login_response.json()["access_token"]
    
    # Change password
    response = client.post(
        "/api/auth/change-password",
        json={
            "old_password": test_user_data["password"],
            "new_password": "newpassword123"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert "Password changed successfully" in response.json()["message"]


def test_change_password_wrong_old(client, test_user_data, test_user):
    """Test password change with wrong old password"""
    # Login first
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    token = login_response.json()["access_token"]
    
    # Try to change password
    response = client.post(
        "/api/auth/change-password",
        json={
            "old_password": "wrongpassword",
            "new_password": "newpassword123"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 401


# ============================================================================
# AUDIT LOG TESTS
# ============================================================================

def test_audit_log_on_login(client, test_user_data, test_user, db: Session):
    """Test that audit log is created on login"""
    client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    
    # Check audit log
    audit_logs = db.query(AuditLog).filter(
        AuditLog.user_id == test_user.id,
        AuditLog.action == "user_login"
    ).all()
    
    assert len(audit_logs) > 0
    assert audit_logs[0].status == "success"


def test_audit_log_on_failed_login(client, db: Session):
    """Test that failed login is logged"""
    client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
    )
    
    # Check audit log
    audit_logs = db.query(AuditLog).filter(
        AuditLog.action == "login_failed"
    ).all()
    
    assert len(audit_logs) > 0
    assert audit_logs[0].status == "failed"
