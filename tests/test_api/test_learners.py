"""
Tests for learner-related API endpoints.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.unit
class TestLearnerRegistration:
    """Tests for learner registration endpoint."""

    def test_successful_registration(self, client: TestClient):
        """Test successful learner registration."""
        learner_data = {
            "email": "new@example.com",
            "username": "newuser",
            "password": "SecurePass123!",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=learner_data)

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == learner_data["email"]
        assert data["username"] == learner_data["username"]
        assert data["native_language"] == learner_data["native_language"]
        assert "learner_id" in data
        assert "access_token" in data
        assert "refresh_token" in data

    def test_duplicate_email(self, client: TestClient, sample_learner):
        """Test registration with duplicate email."""
        learner_data = {
            "email": sample_learner.email,
            "username": "different",
            "password": "SecurePass123!",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=learner_data)

        assert response.status_code == 400
        assert "email" in response.json()["detail"].lower()

    def test_duplicate_username(self, client: TestClient, sample_learner):
        """Test registration with duplicate username."""
        learner_data = {
            "email": "different@example.com",
            "username": sample_learner.username,
            "password": "SecurePass123!",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=learner_data)

        assert response.status_code == 400
        assert "username" in response.json()["detail"].lower()

    def test_invalid_email_format(self, client: TestClient):
        """Test registration with invalid email."""
        learner_data = {
            "email": "invalid-email",
            "username": "testuser",
            "password": "SecurePass123!",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=learner_data)

        assert response.status_code == 422

    def test_weak_password(self, client: TestClient):
        """Test registration with weak password."""
        learner_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "weak",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=learner_data)

        assert response.status_code == 422


@pytest.mark.unit
@pytest.mark.auth
class TestLearnerAuthentication:
    """Tests for authentication endpoints."""

    def test_successful_login(self, client: TestClient, sample_learner):
        """Test successful login."""
        # First create a password hash (in real app, this would be hashed)
        login_data = {
            "username": sample_learner.username,
            "password": "testpassword"  # In real test, use actual password
        }

        response = client.post("/api/v1/auth/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "Bearer"

    def test_invalid_credentials(self, client: TestClient):
        """Test login with invalid credentials."""
        login_data = {
            "username": "nonexistent",
            "password": "wrongpassword"
        }

        response = client.post("/api/v1/auth/login", json=login_data)

        assert response.status_code == 401

    def test_token_refresh(self, client: TestClient, authenticated_client):
        """Test token refresh."""
        client, learner_id = authenticated_client

        # Get refresh token from login (would need to store this)
        refresh_data = {
            "refresh_token": "valid_refresh_token"  # Use actual token
        }

        response = client.post("/api/v1/auth/refresh", json=refresh_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

    def test_logout(self, client: TestClient, authenticated_client):
        """Test logout."""
        client, learner_id = authenticated_client

        response = client.post("/api/v1/auth/logout")

        assert response.status_code == 204


@pytest.mark.unit
@pytest.mark.auth
class TestLearnerProfile:
    """Tests for learner profile endpoints."""

    def test_get_own_profile(self, client: TestClient, authenticated_client):
        """Test getting own learner profile."""
        client, learner_id = authenticated_client

        response = client.get("/api/v1/learners/me")

        assert response.status_code == 200
        data = response.json()
        assert data["learner_id"] == learner_id
        assert "email" in data
        assert "username" in data

    def test_update_profile(self, client: TestClient, authenticated_client):
        """Test updating learner profile."""
        client, learner_id = authenticated_client

        update_data = {
            "weekly_time_commitment_minutes": 120,
            "preferred_learning_style": "visual"
        }

        response = client.patch("/api/v1/learners/me", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["weekly_time_commitment_minutes"] == 120

    def test_unauthorized_access(self, client: TestClient):
        """Test accessing profile without authentication."""
        response = client.get("/api/v1/learners/me")

        assert response.status_code == 401


@pytest.mark.integration
class TestLearnerProfiles:
    """Integration tests for learner profile management."""

    @pytest.mark.asyncio
    async def test_create_language_profile(self, client: TestClient, authenticated_client, db_session):
        """Test creating a new language profile."""
        client, learner_id = authenticated_client

        profile_data = {
            "target_language": "JP",
            "overall_level": "A1",
            "learning_goals": ["conversation", "reading"]
        }

        response = client.post("/api/v1/learners/me/profiles", json=profile_data)

        assert response.status_code == 201
        data = response.json()
        assert data["target_language"] == "JP"
        assert data["overall_level"] == "A1"

    @pytest.mark.asyncio
    async def test_update_level_after_assessment(self, client: TestClient, authenticated_client):
        """Test level update after assessment."""
        client, learner_id = authenticated_client

        # First create a profile
        profile_data = {
            "target_language": "JP",
            "overall_level": "A1"
        }
        client.post("/api/v1/learners/me/profiles", json=profile_data)

        # Simulate assessment result
        update_data = {
            "overall_level": "A2",
            "listening_level": "A1",
            "reading_level": "A2",
            "speaking_level": "A1",
            "writing_level": "A2"
        }

        response = client.patch("/api/v1/learners/me/profiles/JP", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["overall_level"] == "A2"


@pytest.mark.unit
class TestLearnerProgress:
    """Tests for learner progress tracking."""

    def test_get_progress_summary(self, client: TestClient, authenticated_client):
        """Test getting progress summary."""
        client, learner_id = authenticated_client

        response = client.get("/api/v1/learners/me/progress")

        assert response.status_code == 200
        data = response.json()
        assert "total_study_time" in data
        assert "lessons_completed" in data
        assert "current_streak" in data

    def test_get_learning_history(self, client: TestClient, authenticated_client):
        """Test getting learning history."""
        client, learner_id = authenticated_client

        response = client.get("/api/v1/learners/me/history?limit=10")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["sessions"], list)


@pytest.mark.slow
@pytest.mark.e2e
class TestLearnerWorkflow:
    """End-to-end tests for complete learner workflows."""

    def test_new_user_onboarding(self, client: TestClient):
        """Test complete new user onboarding flow."""
        # 1. Register
        registration_data = {
            "email": "newuser@example.com",
            "username": "brandnew",
            "password": "SecurePass123!",
            "native_language": "EN"
        }

        response = client.post("/api/v1/learners/register", json=registration_data)
        assert response.status_code == 201

        token = response.json()["access_token"]
        client.headers["Authorization"] = f"Bearer {token}"

        # 2. Create language profile
        profile_data = {
            "target_language": "JP",
            "overall_level": "unknown",
            "learning_goals": ["travel"]
        }

        response = client.post("/api/v1/learners/me/profiles", json=profile_data)
        assert response.status_code == 201

        # 3. Take diagnostic assessment
        response = client.post("/api/v1/assessments/start", json={
            "assessment_type": "diagnostic",
            "language": "JP"
        })
        assert response.status_code == 201

        assessment_id = response.json()["assessment_id"]

        # 4. Submit assessment results
        results_data = {
            "overall_score": 25,
            "skill_scores": {
                "listening": 8,
                "reading": 10,
                "grammar": 7
            }
        }

        response = client.post(
            f"/api/v1/assessments/{assessment_id}/submit",
            json=results_data
        )
        assert response.status_code in [200, 202]  # May be async

        # 5. Verify profile updated with assessed level
        response = client.get("/api/v1/learners/me/profiles/JP")
        assert response.status_code == 200

        profile = response.json()
        assert profile["overall_level"] in ["A1", "A2"]  # Should be set

        # 6. Get recommended lessons
        response = client.get("/api/v1/lessons/recommended?language=JP")
        assert response.status_code == 200

        recommendations = response.json()
        assert len(recommendations["lessons"]) > 0
