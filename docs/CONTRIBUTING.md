# Contributing to Multilingual Language Tutor

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Research Alignment](#research-alignment)

## Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and considerate
- Use inclusive language
- Focus on constructive feedback
- Assume good intentions

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- Docker and Docker Compose (for local development)

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/your-org/multilingual-language-tutor.git
cd multilingual-language-tutor

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Start services with Docker Compose
docker-compose up -d postgres redis

# Run database migrations
alembic upgrade head

# Run tests
python tests/run_tests.py --unit
```

## Development Workflow

### Branch Strategy

- `main`: Production code, always deployable
- `develop`: Integration branch for features
- `feature/*`: Feature branches
- `bugfix/*`: Bug fix branches
- `hotfix/*`: Urgent production fixes

### Creating a Feature Branch

```bash
# From develop branch
git checkout develop
git pull origin develop

# Create feature branch
git checkout -b feature/your-feature-name

# Make your changes
git add .
git commit -m "feat: description of your feature"

# Push to remote
git push origin feature/your-feature-name
```

### Commit Message Convention

We follow conventional commits:

```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Test additions/changes
- `refactor`: Code refactoring
- `chore`: Maintenance tasks
- `perf`: Performance improvements
- `style`: Code style changes (formatting, etc.)

Examples:
```bash
feat(srs): implement interval calculation for SuperMemo-2
fix(auth): resolve token refresh expiration issue
docs(api): update authentication endpoint documentation
test(lessons): add lesson validation tests
```

### Pull Request Process

1. Ensure your branch is up-to-date with `develop`
2. Run all tests locally
3. Create pull request to `develop`
4. Fill PR template completely
5. Request reviews from appropriate team members
6. Address review feedback
7. Maintain clean commit history (rebase/squash as needed)

### Code Review Guidelines

**For Reviewers:**
- Review within 2 business days
- Provide constructive, specific feedback
- Check for research alignment
- Verify test coverage
- Check documentation updates

**For Authors:**
- Respond to all feedback
- Explain non-obvious decisions
- Update tests and documentation
- Keep PR size manageable (<500 lines ideal)

## Coding Standards

### Python Code Style

We follow PEP 8 with additional guidelines:

```python
# Good: Clear, descriptive names
def calculate_next_review_interval(ease_factor: float, interval: int) -> int:
    """Calculate the next review interval using SuperMemo-2 algorithm."""
    return max(1, int(interval * ease_factor))

# Bad: Unclear names, missing type hints
def calc(n, f):
    return n * f
```

### Type Hints

Required for all functions:

```python
from typing import List, Dict, Optional

def get_learner_profiles(
    learner_id: UUID,
    target_language: Optional[str] = None
) -> List[LearnerProfile]:
    """Retrieve learner profiles, optionally filtered by language."""
    ...
```

### Documentation Strings

Use Google style docstrings:

```python
def process_srs_review(
    item_id: UUID,
    quality: int,
    response_time: float
) -> ReviewResult:
    """Process an SRS review and update scheduling.

    Args:
        item_id: Unique identifier for the SRS item
        quality: Quality rating from 0-5 (5=perfect recall)
        response_time: Time taken to respond in seconds

    Returns:
        ReviewResult containing updated scheduling information

    Raises:
        ValueError: If quality not in range 0-5
        ItemNotFoundError: If item_id doesn't exist

    Example:
        >>> result = process_srs_review(uuid.uuid4(), 5, 2.5)
        >>> result.success
        True
    """
    ...
```

### Error Handling

```python
# Good: Specific exceptions with context
try:
    learner = await get_learner(learner_id)
except DatabaseError as e:
    logger.error(f"Database error fetching learner {learner_id}: {e}")
    raise LearnerNotFoundError(f"Unable to load learner {learner_id}") from e

# Bad: Generic exceptions, no context
try:
    learner = get_learner(learner_id)
except Exception:
    raise Error("Failed")
```

### Constants and Configuration

```python
# Use UPPER_CASE for constants
MAX_SRS_ITEMS_PER_SESSION = 50
DEFAULT_EASE_FACTOR = 2.5

# Configuration in dedicated config file
# config/settings.py
class Settings:
    APP_NAME: str = "Multilingual Language Tutor"
    MAX_CONNECTIONS: int = 20
```

## Testing Guidelines

### Test Coverage Requirements

- New code: Minimum 90% coverage
- Critical paths (SRS, hooks, auth): 95%+ coverage
- Research algorithms: 100% coverage

### Test Structure

```python
import pytest
from fixtures import sample_learner, db_session

@pytest.mark.unit
class TestSRSAlgorithm:
    """Unit tests for SuperMemo-2 algorithm."""

    def test_interval_calculation(self):
        """Test interval calculation increases with successful reviews."""
        scheduler = SuperMemo2()
        item = scheduler.create_new_item()

        result = scheduler.process_review(item, quality=5)

        assert result.interval > item.interval

    @pytest.mark.parametrize("quality,expected_change", [
        (5, "increase"),
        (3, "slight_increase"),
        (1, "reset")
    ])
    def test_quality_impact(self, quality, expected_change):
        """Test different quality ratings affect interval appropriately."""
        ...
```

### Research Methodology Tests

Test that implementations match research specifications:

```python
def test_supermemo2_research_spec():
    """Verify SuperMemo-2 implementation matches research specification."""
    # Test EF formula: EF' = EF + (0.1 - (5-Q) * (0.08 + (5-Q) * 0.02))
    scheduler = SuperMemo2()
    item = scheduler.create_new_item()

    # Quality 5 should increase EF slightly
    result = scheduler.process_review(item, quality=5)
    expected_ef = 2.5 + 0.1  # EF=2.5, Q=5
    assert abs(result.ease_factor - expected_ef) < 0.01
```

## Documentation

### Required Documentation

All contributions must include:

1. **Code Documentation**:
   - Docstrings for all functions/classes
   - Inline comments for complex logic
   - Type hints for parameters

2. **Update Documentation**:
   - API changes: Update OpenAPI spec
   - New features: Update README or relevant docs
   - Research methods: Update RESEARCH-PAPER-KNOWLEDGE-BRAIN.md

3. **Examples**:
   - Usage examples for new features
   - Migration guides for breaking changes

### Documentation Style

```python
# Good: Clear, explains why
def calculate_i_plus_one_threshold(learner_level: str) -> int:
    """Calculate new vocabulary threshold for i+1 principle.

    According to Nation (2001), learners need 95-98% known vocabulary
    for successful comprehension. This function calculates the maximum
    new words (10% new items for i+1 level).

    Args:
        learner_level: CEFR level of learner (A1-C2)

    Returns:
        Maximum number of new vocabulary items per lesson
    """
    # 10% of total vocabulary based on level
    vocab_sizes = {"A1": 100, "A2": 300, "B1": 800, "B2": 1500, "C1": 3000}
    return int(vocab_sizes.get(learner_level, 1500) * 0.10)

# Bad: No explanation, magic numbers
def calc_thresh(level):
    return {"A1": 10, "A2": 30}.get(level, 150)
```

## Research Alignment

All educational features must align with established SLA research:

### Validation Checklist

Before implementing educational features:

- [ ] Identify relevant research papers
- [ ] Document the research foundation
- [ ] Create implementation following research specifications
- [ ] Add tests validating research alignment
- [ ] Update RESEARCH-PAPER-KNOWLEDGE-BRAIN.md

### Example: Comprehensible Input

```python
def validate_i_plus_one_compliance(lesson: Lesson) -> ValidationResult:
    """Validate lesson follows i+1 principle (95-98% known vocabulary)."""
    vocabulary = lesson.get_vocabulary_items()
    new_items = [v for v in vocabulary if v.is_new]

    # Research: Nation (2001) - 95-98% known for i+1
    known_ratio = 1 - (len(new_items) / len(vocabulary))

    if known_ratio < 0.95:
        return ValidationResult(
            valid=False,
            issue=f"Only {known_ratio:.1%} known vocabulary. Need 95-98% for i+1."
        )

    return ValidationResult(valid=True)
```

## Additional Resources

### Project Structure

See [PROJECT-ARCHITECTURE.md](docs/PROJECT-ARCHITECTURE.md) for detailed project structure.

### Research Foundation

See [RESEARCH-PAPER-KNOWLEDGE-BRAIN.md](RESEARCH-PAPER-KNOWLEDGE-BRAIN.md) for research methodology.

### API Documentation

See [api/specs/openapi.yaml](api/specs/openapi.yaml) for API documentation.

## Getting Help

- Create an issue for bugs or feature requests
- Start a discussion for questions
- Check existing issues and discussions first

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Multilingual Language Tutor! Your contributions help make language learning more effective and enjoyable for learners worldwide.
