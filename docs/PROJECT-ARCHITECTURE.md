# Project Architecture

This document describes the architecture and design of the Multilingual Language Tutor system.

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Component Design](#component-design)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Deployment](#deployment)
- [Security](#security)

## Overview

The Multilingual Language Tutor is a research-backed language learning platform that supports 8 languages (EN, JP, CN, KR, VN, RU, FR, TH) with features including:

- **Spaced Repetition System (SRS)**: SuperMemo-2 and Leitner Box implementations
- **Hook System**: Event-driven architecture for lifecycle management
- **Comprehensible Input**: i+1 principle content delivery
- **Assessments**: CEFR-aligned placement and progress assessments
- **Contrastive Analysis**: L1→L2 comparison for personalized learning

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Client Layer                        │
│  (Web App, Mobile App - REST API Consumers)                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                       │
│  (Authentication, Rate Limiting, Request Routing)             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   API    │  │   SRS    │  │  Hooks   │  │   Assess │   │
│  │ Routes   │  │ Engine   │  │ System   │  │ ments    │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Lessons │  │ Progress │  │ Research │  │  Contrast│   │
│  │ Service  │  │ Tracking │  │ Methods  │  │  Analysis│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │Database  │  │  Cache   │  │   File   │  │ Message  │   │
│  │(Postgres)│  │ (Redis)  │  │ Storage  │  │  Queue   │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Component Design

### API Layer (`api/`)

**Purpose**: HTTP interface for client applications

**Key Components**:
- `main.py`: FastAPI application setup
- `routes/`: API endpoint definitions organized by resource
- `dependencies.py`: Shared dependencies (auth, database)
- `middleware.py`: Custom middleware (CORS, logging)

**Design Principles**:
- RESTful resource modeling
- OpenAPI 3.0 specification
- JWT-based authentication
- Comprehensive error handling

**Example**:
```python
# api/routes/lessons.py
@router.get("/recommended")
async def get_recommended_lessons(
    language: language_code,
    learner_id: UUID,
    current_learner: Learner = Depends(get_current_learner),
    db: AsyncSession = Depends(get_db)
) -> List[Lesson]:
    """Get personalized lesson recommendations using research-aligned algorithms."""
    ...
```

### SRS Engine (`scripts/supermemo.py`, `scripts/leitner.py`)

**Purpose**: Spaced repetition scheduling algorithms

**Key Components**:
- `SuperMemo2`: Implements SuperMemo-2 algorithm
- `LeitnerSystem`: Implements Leitner Box System
- `HybridScheduler`: Combines both approaches

**Research Alignment**:
- SuperMemo-2: Based on Wozniak (1990s)
- Leitner: Based on Leitner (1970s)
- Forgetting curve: Ebbinghaus (1885)

**Example**:
```python
class SuperMemo2:
    def calculate_next_review(self, item: SRSItem, quality: int) -> ReviewResult:
        """Calculate next review date using SuperMemo-2 algorithm.

        Formula: I(1) = I(n) * EF
        EF' = EF + (0.1 - (5-Q) * (0.08 + (5-Q) * 0.02))
        """
        ...
```

### Hook System (`hooks/`)

**Purpose**: Event-driven architecture for lifecycle management

**Key Components**:
- `__init__.py`: HookRegistry class
- `implementations.py`: Specific hook implementations
- Priority-based execution
- Stop-on-failure support

**Hook Types**:
- Session lifecycle (start, end, save)
- Assessment events (complete, level_change)
- Learning events (lesson_complete, srs_review)
- System events (error, milestone)

**Example**:
```python
@hook_registry.register_hook("session_start", priority=HookPriority.HIGH)
async def load_learner_profile(context: HookContext) -> HookResult:
    """Load learner profile at session start."""
    profile = await get_profile(context.data["learner_id"])
    return HookResult(success=True, data={"profile": profile})
```

### Database Layer (`database/`)

**Purpose**: Data persistence and retrieval

**Key Components**:
- `models.py`: SQLAlchemy ORM models
- `migrations/`: Alembic database migrations
- `repositories/`: Data access layer
- `schemas/`: Pydantic models for API

**Design Principles**:
- ACID compliance for critical operations
- Foreign key relationships
- Indexes for query performance
- Check constraints for data validation

**Key Tables**:
- `learners`: User accounts
- `learner_profiles`: Per-language learning profiles
- `learning_sessions`: Study session tracking
- `srs_items`: Spaced repetition items
- `srs_review_history`: Review performance tracking
- `progress_metrics`: Learning progress data

## Data Flow

### Authentication Flow

```
1. Client → POST /api/v1/auth/login
2. API Gateway → Validate credentials
3. Application → Generate JWT tokens
4. Database → Record login session
5. Client → Receive tokens
6. Subsequent requests → Include Bearer token
```

### Lesson Learning Flow

```
1. Client → Request lesson recommendations
2. API → Check learner profile
3. Application → Apply contrastive analysis
4. Application → Filter by i+1 principle
5. Database → Fetch lesson content
6. Application → Deliver lesson with scaffolding
7. Hooks → Track progress
8. SRS → Schedule new/review items
```

### SRS Review Flow

```
1. Client → Request due items
2. SRS Engine → Get items due for review
3. Database → Fetch item data
4. Client → Present item to learner
5. Learner → Provide quality rating
6. SRS Engine → Calculate next review
7. Hooks → Update learner metrics
8. Database → Save review history
```

## Technology Stack

### Backend

- **Language**: Python 3.11+
- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0 (async)
- **Database**: PostgreSQL 14+
- **Cache**: Redis 7+
- **Authentication**: JWT (PyJWT)

### Testing

- **Framework**: pytest
- **Coverage**: pytest-cov
- **Async**: pytest-asyncio
- **API Testing**: TestClient (FastAPI)

### Infrastructure

- **Container**: Docker, Docker Compose
- **Orchestration**: Kubernetes
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus, Grafana
- **Logging**: Structlog

### Development

- **Type Checking**: mypy
- **Linting**: ruff
- **Formatting**: black (optional)

## Deployment

### Environments

- **Development**: Local Docker Compose
- **Staging**: Kubernetes cluster (testing)
- **Production**: Kubernetes cluster (multi-region)

### Deployment Strategy

- **Blue-Green**: Zero-downtime deployments
- **Health Checks**: /health endpoint
- **Rollback**: Automated on failure
- **Scaling**: Horizontal Pod Autoscaler

### Monitoring

- **Metrics**: Prometheus endpoint (/metrics)
- **Logs**: Structured JSON logs
- **Traces**: OpenTelemetry (optional)
- **Alerts**: Alertmanager

## Security

### Authentication

- JWT tokens with expiration
- Refresh token rotation
- Secure password hashing (bcrypt)
- Rate limiting on auth endpoints

### Authorization

- Role-based access control (RBAC)
- Resource-level permissions
- API key authentication for services

### Data Security

- Encryption at rest (database)
- Encryption in transit (TLS)
- Secrets management (HashiCorp Vault/AWS Secrets Manager)
- Regular security audits

### API Security

- CORS configuration
- Rate limiting per endpoint
- Request validation
- SQL injection prevention (ORM)
- XSS protection

## Performance

### Caching Strategy

- Redis for session data
- Application-level caching for expensive queries
- CDN for static assets

### Database Optimization

- Connection pooling (PgBouncer)
- Read replicas for analytics queries
- Partitioning for large tables (srs_review_history)
- Indexes on foreign keys and query patterns

### Scalability

- Stateless application layer
- Horizontal scaling via Kubernetes
- Database sharding (if needed)
- CDN for static content delivery

## Research Alignment

All educational features are grounded in established SLA research:

### Key Research Areas

1. **Comprehensible Input** (Krashen, 1985)
   - i+1 principle implementation
   - 95-98% known vocabulary threshold

2. **Spaced Repetition** (Ebbinghaus, 1885; Wozniak, 1990s)
   - SuperMemo-2 algorithm
   - Leitner Box System
   - Forgetting curve optimization

3. **Interaction Hypothesis** (Long, 1996)
   - Communicative activities
   - Negotiation of meaning
   - Information gap tasks

4. **Output Hypothesis** (Swain, 1985)
   - Production tasks
   - Writing practice
   - Speaking activities

5. **Noticing Hypothesis** (Schmidt, 1990)
   - Form-focused instruction
   - Error correction
   - Awareness-raising activities

## Maintenance

### Regular Tasks

- **Weekly**: Review error rates and performance metrics
- **Monthly**: Update dependencies, security patches
- **Quarterly**: Major version updates, feature planning
- **Annually**: Architecture review, cost optimization

### On-Call Rotation

- 24/7 coverage for production issues
- PagerDuty for alert routing
- Runbooks for common issues
- Post-incident reviews

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## License

MIT License - See [LICENSE](LICENSE) file for details.
