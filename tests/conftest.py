"""
Pytest configuration and fixtures for testing.
Provides database, client, and authentication fixtures.
"""

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from datetime import datetime
from uuid import uuid4

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from database.models import Base, Learner, LearnerProfile, SRSEItem
from api.main import app
from api.dependencies import get_db


# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://test:test@localhost/test_langtutor"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def engine():
    """Create test database engine."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Cleanup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def db_session(engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async_session_maker = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session):
    """Create test client with database override."""
    from fastapi.testclient import TestClient

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
async def authenticated_client(client):
    """Create authenticated test client."""
    # Create test learner
    learner_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "TestPass123!",
        "native_language": "EN"
    }

    response = client.post("/api/v1/learners/register", json=learner_data)
    assert response.status_code == 201

    token_data = response.json()
    token = token_data["access_token"]

    # Add token to client headers
    client.headers["Authorization"] = f"Bearer {token}"

    yield client, token_data["learner_id"]


@pytest.fixture
async def sample_learner(db_session):
    """Create sample learner in database."""
    learner = Learner(
        email="sample@example.com",
        username="sampleuser",
        native_language="EN",
        account_status="active"
    )
    db_session.add(learner)
    await db_session.flush()

    profile = LearnerProfile(
        learner_id=learner.learner_id,
        target_language="JP",
        overall_level="A1",
        listening_level="A1",
        reading_level="A2",
        speaking_level="A1",
        writing_level="A2",
        overall_confidence=0.6,
        learning_goals=["basic_conversation", "travel_preparation"]
    )
    db_session.add(profile)
    await db_session.commit()
    await db_session.refresh(learner)

    return learner


@pytest.fixture
async def sample_srs_items(db_session, sample_learner):
    """Create sample SRS items for testing."""
    items = []

    vocabulary_data = [
        {"item": "こんにちは", "translation": "Hello", "item_type": "vocabulary"},
        {"item": "ありがとう", "translation": "Thank you", "item_type": "vocabulary"},
        {"item": "すみません", "translation": "Excuse me", "item_type": "vocabulary"}
    ]

    for i, data in enumerate(vocabulary_data):
        item = SRSEItem(
            learner_id=sample_learner.learner_id,
            profile_id=sample_learner.profiles[0].profile_id,
            language="JP",
            item_category=data["item_type"],
            item_content=data["item"],
            translation=data["translation"],
            difficulty_band="A1",
            next_review_at=datetime.utcnow(),
            interval_days=1,
            ease_factor=2.5,
            repetitions=0,
            leitner_box=1,
            item_state="active"
        )
        items.append(item)

    db_session.add_all(items)
    await db_session.commit()

    return items


@pytest.fixture
def mock_session_data():
    """Mock session data for testing."""
    return {
        "session_type": "lesson",
        "language": "JP",
        "level_at_time": "A1",
        "activities": [
            {"type": "vocabulary", "duration_minutes": 5, "items_reviewed": 10},
            {"type": "grammar", "duration_minutes": 8, "items_reviewed": 5}
        ],
        "srs_items_reviewed": 15,
        "srs_items_new": 5,
        "srs_items_correct": 12,
        "learner_satisfaction": 4,
        "perceived_difficulty": 3,
        "affective_filter_state": "normal"
    }


@pytest.fixture
def mock_lesson_data():
    """Mock lesson data for testing."""
    return {
        "language": "JP",
        "cefr_level": "A1",
        "lesson_type": "integrated",
        "topic": "greetings_and_introductions",
        "title": "Basic Greetings",
        "description": "Learn common Japanese greetings",
        "objectives": [
            "Use formal and informal greetings appropriately",
            "Introduce yourself politely",
            "Respond to common greetings"
        ],
        "duration_minutes": 20,
        "content": {
            "warm_up": {
                "activity": "vocabulary_preview",
                "items": ["こんにちは", "こんばんは", "おはよう"]
            },
            "core_content": {
                "explanations": ["Greeting etiquette", "Formal vs informal"],
                "examples": ["こんにちは、元気ですか", "初めまして"]
            },
            "practice": {
                "exercises": ["matching", "fill_in_blanks", "conversation"]
            }
        }
    }


@pytest.fixture
def mock_assessment_data():
    """Mock assessment data for testing."""
    return {
        "language": "JP",
        "assessment_type": "cefr_diagnostic",
        "cefr_level": "A1",
        "skill_focus": "integrated",
        "title": "Japanese Placement Assessment",
        "description": "Determine your CEFR level in Japanese",
        "duration_minutes": 45,
        "sections": [
            {
                "section_id": "listening",
                "title": "Listening Comprehension",
                "duration_minutes": 15,
                "question_count": 10
            },
            {
                "section_id": "grammar",
                "title": "Grammar Knowledge",
                "duration_minutes": 15,
                "question_count": 15
            },
            {
                "section_id": "vocabulary",
                "title": "Vocabulary Range",
                "duration_minutes": 15,
                "question_count": 20
            }
        ],
        "scoring_rubric": {
            "A1": {"min_score": 0, "max_score": 30},
            "A2": {"min_score": 31, "max_score": 50},
            "B1": {"min_score": 51, "max_score": 70}
        }
    }


# Test configuration markers
def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line(
        "markers", "unit: Unit tests (fast, isolated)"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests (slower, require services)"
    )
    config.addinivalue_line(
        "markers", "e2e: End-to-end tests (slowest, full workflow)"
    )
    config.addinivalue_line(
        "markers", "slow: Slow-running tests"
    )
    config.addinivalue_line(
        "markers", "auth: Tests requiring authentication"
    )
    config.addinivalue_line(
        "markers", "srs: Tests for spaced repetition system"
    )
    config.addinivalue_line(
        "markers", "hooks: Tests for hook system"
    )
