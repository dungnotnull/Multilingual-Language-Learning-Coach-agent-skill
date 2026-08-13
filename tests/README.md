# Testing Documentation

## Overview

This test suite provides comprehensive coverage for the Multilingual Language Tutor application, including unit tests, integration tests, and end-to-end tests.

## Test Structure

```
tests/
├── conftest.py              # Pytest configuration and fixtures
├── run_tests.py            # Test runner script
├── README.md               # This file
├── test_api/              # API endpoint tests
│   ├── test_learners.py   # Learner management tests
│   ├── test_lessons.py    # Lesson content tests
│   ├── test_srs.py        # SRS endpoint tests
│   └── test_assessments.py # Assessment tests
├── test_srs/              # SRS algorithm tests
│   ├── test_algorithms.py # SuperMemo-2 and Leitner tests
│   └── test_scheduling.py # Scheduling logic tests
├── test_hooks/            # Hook system tests
│   ├── test_system.py     # Registry and execution tests
│   ├── test_implementations.py # Specific hook tests
│   └── test_lifecycle.py  # Lifecycle workflow tests
├── test_research/         # Research methodology tests
│   ├── test_i_plus_one.py # Comprehensible input tests
│   ├── test_interaction.py # Interaction hypothesis tests
│   └── test_affective.py  # Affective filter tests
└── test_integration/      # Full integration tests
    ├── test_workflows.py  # Complete user workflows
    └── test_database.py   # Database integration tests
```

## Running Tests

### Run All Tests

```bash
python tests/run_tests.py
```

### Run Specific Test Types

```bash
# Unit tests only (fast)
python tests/run_tests.py --unit

# Integration tests
python tests/run_tests.py --integration

# End-to-end tests
python tests/run_tests.py --e2e

# Fast tests only (skip slow tests)
python tests/run_tests.py --fast
```

### Run with Coverage

```bash
python tests/run_tests.py --coverage
```

This generates:
- Terminal coverage report
- HTML coverage report in `htmlcov/` directory

### Run Specific Test Files

```bash
# Run specific test file
pytest tests/test_api/test_learners.py -v

# Run specific test class
pytest tests/test_api/test_learners.py::TestLearnerRegistration -v

# Run specific test method
pytest tests/test_api/test_learners.py::TestLearnerRegistration::test_successful_registration -v
```

### Run with Markers

```bash
# Run only SRS tests
pytest -m srs -v

# Run only hook tests
pytest -m hooks -v

# Run only auth tests
pytest -m auth -v

# Skip slow tests
pytest -m "not slow" -v

# Run multiple markers
pytest -m "srs and not slow" -v
```

## Fixtures

### Database Fixtures

- `engine`: Creates test database engine
- `db_session`: Provides async database session
- `client`: Provides test API client with database override

### Auth Fixtures

- `authenticated_client`: Provides client with authentication token
- `sample_learner`: Creates test learner in database

### Data Fixtures

- `sample_srs_items`: Creates test SRS items
- `mock_session_data`: Mock session data
- `mock_lesson_data`: Mock lesson data
- `mock_assessment_data`: Mock assessment data

## Test Markers

Use pytest markers to categorize tests:

```python
@pytest.mark.unit
def test_fast_isolated_test():
    """Fast, isolated unit test."""
    pass

@pytest.mark.integration
async def test_with_database():
    """Integration test requiring database."""
    pass

@pytest.mark.e2e
async def test_complete_workflow():
    """End-to-end test of complete user workflow."""
    pass

@pytest.mark.slow
def test_long_running():
    """Test that takes significant time."""
    pass

@pytest.mark.auth
def test_requires_auth():
    """Test requiring authentication."""
    pass

@pytest.mark.srs
def test_spaced_repetition():
    """Test for SRS functionality."""
    pass

@pytest.mark.hooks
def test_hook_system():
    """Test for hook system."""
    pass
```

## Writing New Tests

### Unit Test Template

```python
import pytest
from your_module import YourClass

@pytest.mark.unit
class TestYourClass:
    """Tests for YourClass functionality."""

    @pytest.fixture
    def instance(self):
        """Create test instance."""
        return YourClass(param="test")

    def test_something(self, instance):
        """Test something important."""
        result = instance.method()
        assert result == expected

    def test_edge_case(self, instance):
        """Test edge case."""
        result = instance.method(edge_case_value)
        assert result == expected_edge_result
```

### Integration Test Template

```python
import pytest
from database.models import YourModel

@pytest.mark.integration
class TestDatabaseIntegration:
    """Integration tests with database."""

    @pytest.mark.asyncio
    async def test_create_and_retrieve(self, db_session):
        """Test creating and retrieving from database."""
        # Create
        item = YourModel(field="value")
        db_session.add(item)
        await db_session.commit()

        # Retrieve
        result = await db_session.get(YourModel, item.id)
        assert result.field == "value"
```

### API Test Template

```python
import pytest
from fastapi.testclient import TestClient

@pytest.mark.unit
class TestEndpoint:
    """Tests for API endpoint."""

    def test_successful_request(self, authenticated_client):
        """Test successful API request."""
        client, learner_id = authenticated_client

        response = client.get("/api/v1/endpoint")

        assert response.status_code == 200
        data = response.json()
        assert data["field"] == "expected"

    def test_unauthorized_request(self, client):
        """Test unauthorized request."""
        response = client.get("/api/v1/endpoint")

        assert response.status_code == 401
```

## Test Coverage Goals

### Current Coverage Targets

- **Overall Code Coverage**: 85%+
- **Critical Path Coverage**: 95%+
  - SRS algorithms
  - Hook system
  - Authentication
  - Database operations
- **API Endpoint Coverage**: 90%+
- **Research Methodology Coverage**: 80%+

### Coverage by Module

| Module | Target | Current |
|--------|--------|---------|
| SRS Algorithms | 95% | TBD |
| Hook System | 95% | TBD |
| API Routes | 90% | TBD |
| Database Models | 85% | TBD |
| Scripts | 80% | TBD |
| Research Logic | 80% | TBD |

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test_langtutor
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e ".[test]"

      - name: Run unit tests
        run: python tests/run_tests.py --unit --coverage

      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

## Best Practices

### DO

- **Use fixtures** for common setup
- **Keep tests fast** - mock external dependencies
- **Test edge cases** - boundaries, nulls, invalid input
- **Use descriptive names** - test_should_return_error_when_input_invalid
- **Test one thing** - each test should verify one behavior
- **Clean up** - use fixtures with proper cleanup
- **Use type hints** - better IDE support and documentation

### DON'T

- **Don't test implementation details** - test behavior
- **Don't use print statements** - use assertions and logs
- **Don't skip writing tests** for "simple" code
- **Don't make tests dependent** on execution order
- **Don't hardcode values** - use fixtures
- **Don't ignore failing tests** - fix or document known issues

## Debugging Tests

### Run with Detailed Output

```bash
# Very verbose
pytest -vv -s tests/test_file.py

# Show local variables on failure
pytest -l tests/test_file.py

# Drop into debugger on failure
pytest --pdb tests/test_file.py
```

### Run Specific Failure

```bash
# Run only last failed tests
pytest --lf

# Run only failed tests from last run
pytest --ff

# Clear failed test cache
pytest --cache-clear
```

### Debug with Print

```python
def test_something():
    # Use caplog for logging
    import logging
    import pytest

    def test_with_logging(caplog):
        with caplog.at_level(logging.DEBUG):
            your_function()
        assert "expected message" in caplog.text
```

## Test Data Management

### Factories

Use factory functions for creating test data:

```python
@pytest.fixture
def learner_factory(db_session):
    """Factory for creating learners."""
    def create(**kwargs):
        defaults = {
            "email": "test@example.com",
            "username": "testuser",
            "native_language": "EN"
        }
        defaults.update(kwargs)

        learner = Learner(**defaults)
        db_session.add(learner)
        db_session.commit()
        return learner

    return create

# Use in tests
def test_with_factory(learner_factory):
    learner1 = learner_factory(username="user1")
    learner2 = learner_factory(username="user2", native_language="JP")
```

## Performance Testing

### Timing Tests

```python
import time

@pytest.mark.slow
def test_performance():
    """Test that operation completes within time limit."""
    start = time.time()

    result = expensive_operation()

    duration = time.time() - start

    assert result.success
    assert duration < 5.0  # Should complete in under 5 seconds
```

### Load Testing

```python
@pytest.mark.slow
async def test_concurrent_requests(client):
    """Test handling concurrent requests."""
    import asyncio

    async def make_request():
        return client.get("/api/v1/endpoint")

    # Run 100 concurrent requests
    results = await asyncio.gather(*[make_request() for _ in range(100)])

    # All should succeed
    assert all(r.status_code == 200 for r in results)
```

## Troubleshooting

### Common Issues

**Database connection errors**:
- Ensure test database is running
- Check connection string in conftest.py
- Verify database credentials

**Import errors**:
- Ensure PYTHONPATH includes project root
- Check that all dependencies are installed
- Verify module structure

**Flaky tests**:
- Tests that fail intermittently
- Check for timing dependencies
- Use proper async/await handling
- Add explicit waits where needed

**Slow tests**:
- Profile with `--durations=10`
- Identify bottlenecks
- Mock external services
- Use fixtures efficiently

## Contributing Tests

When contributing new tests:

1. **Place in appropriate directory** - unit tests in test_*/, integration in test_integration/
2. **Use appropriate markers** - @pytest.mark.unit, @pytest.mark.integration, etc.
3. **Follow naming conventions** - test_*, class names Test*
4. **Add docstrings** - explain what and why
5. **Update this README** - if adding new test categories
6. **Ensure coverage** - new code should have corresponding tests

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/14/orm/persistence_techniques.html#unit-of-work-transaction-patterns)
- [Async Testing](https://pytest-asyncio.readthedocs.io/)
