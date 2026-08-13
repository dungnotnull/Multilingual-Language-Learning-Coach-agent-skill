# API Deployment Guide

## Overview

This guide covers deploying the Multilingual Language Tutor API to production environments, including infrastructure setup, configuration, security hardening, and monitoring.

## Prerequisites

- Docker and Docker Compose installed
- PostgreSQL 14+ database
- Redis 7+ for caching
- SSL certificates (Let's Encrypt or commercial)
- Domain name configured with DNS
- Minimum 2GB RAM, 20GB disk space

## Quick Start (Docker Compose)

### 1. Environment Configuration

Create `.env` file:

```env
# Application
APP_ENV=production
APP_DEBUG=false
APP_URL=https://api.example.com
APP_PORT=8000

# Database
DATABASE_URL=postgresql://user:password@db:5432/langtutor
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://redis:6379/0
REDIS_CACHE_TTL=3600

# JWT
JWT_SECRET_KEY=your-secret-key-min-32-chars
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_BURST=100

# CORS
CORS_ORIGINS=https://app.example.com,https://www.example.com

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Feature Flags
ENABLE_ANALYTICS=true
ENABLE_PRONUNCIATION=true
ENABLE_ROLE_PLAY=true
```

### 2. Docker Compose Deployment

`docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    image: langtutor-api:latest
    ports:
      - "8000:8000"
    environment:
      - APP_ENV=production
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  db:
    image: postgres:14-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=langtutor
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

### 3. NGINX Configuration

`nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream api {
        server api:8000;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=auth_limit:10m rate=5r/s;

    # Logging
    access_log /var/log/nginx/access.log;
    error_log /var/log/nginx/error.log;

    server {
        listen 443 ssl http2;
        server_name api.example.com;

        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        add_header X-Frame-Options DENY always;
        add_header X-Content-Type-Options nosniff always;
        add_header X-XSS-Protection "1; mode=block" always;

        # API endpoints
        location /api/v1/auth/ {
            limit_req zone=auth_limit burst=10 nodelay;
            proxy_pass http://api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        location /api/ {
            limit_req zone=api_limit burst=20 nodelay;
            proxy_pass http://api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Health check (no rate limit)
        location /health {
            proxy_pass http://api;
            access_log off;
        }
    }

    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name api.example.com;
        return 301 https://$server_name$request_uri;
    }
}
```

### 4. Deploy

```bash
# Build and start services
docker-compose up -d

# Run database migrations
docker-compose exec api python -m alembic upgrade head

# Check service health
docker-compose ps
curl https://api.example.com/health
```

## Cloud Deployment Options

### AWS (ECS + RDS + ElastiCache)

```terraform
# Terraform configuration example
resource "aws_ecs_task_definition" "api" {
  family = "langtutor-api"
  
  container_definitions = jsonencode([
    {
      name      = "api"
      image     = "langtutor-api:latest"
      essential = true
      
      port_mappings = [{
        containerPort = 8000
        protocol      = "tcp"
      }]
      
      environment = [
        { name = "APP_ENV", value = "production" },
        { name = "DATABASE_URL", value = var.database_url }
      ]
      
      secrets = [
        { name = "JWT_SECRET_KEY", value_from = aws_secretsmanager_secret.jwt.arn }
      ]
      
      health_check = {
        command     = ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"]
        interval    = 30
        timeout     = 5
        retries     = 3
        start_period = 60
      }
      
      memory_reservation = 512
      memory            = 1024
      cpu               = 512
    }
  ])
}
```

### Google Cloud (Cloud Run + Cloud SQL + Memorystore)

```yaml
# cloudrun.yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: langtutor-api
spec:
  template:
    spec:
      containers:
      - image: gcr.io/project/langtutor-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: APP_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: cloudsql-db
              key: database-url
        - name: REDIS_URL
          value: "redis://10.0.0.3:6379"
        resources:
          limits:
            memory: "1Gi"
            cpu: "1000m"
          requests:
            memory: "512Mi"
            cpu: "500m"
```

### Azure (Container Instances + Azure Database + Azure Cache)

```bash
# Deploy with Azure CLI
az container create \
  --resource-group langtutor-rg \
  --name langtutor-api \
  --image langtutor-api:latest \
  --cpu 2 \
  --memory 2 \
  --ports 8000 \
  --environment-variables \
    APP_ENV=production \
    DATABASE_URL=$DATABASE_URL \
  --secure-environment-variables \
    JWT_SECRET_KEY=$JWT_SECRET_KEY
```

## Security Hardening

### 1. Secrets Management

Use AWS Secrets Manager, HashiCorp Vault, or Azure Key Vault:

```python
# secrets.py
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# Use in application
jwt_secret = get_secret('langtutor/jwt')
db_password = get_secret('langtutor/database')
```

### 2. Network Security

- **VPC**: Deploy in private subnet with NAT gateway
- **Security Groups**: Whitelist specific IPs/subnets
- **WAF**: Enable AWS WAF or Cloudflare for DDoS protection
- **Firewall**: Configure iptables or security groups

### 3. Application Security

```python
# security.py
from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)

# Rate limiting
limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Stricter limits on auth endpoints
@app.route("/api/v1/auth/login")
@limiter.limit("5 per minute")
def login():
    pass

# CORS
from flask_cors import CORS
CORS(app, origins=["https://app.example.com"])

# Security headers
from flask_talisman import Talisman
Talisman(app, force_https=True)
```

### 4. Database Security

```sql
-- Create restricted application user
CREATE USER langtutor_app WITH PASSWORD 'secure_password';

-- Grant only necessary permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO langtutor_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO langtutor_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO langtutor_app;

-- Enable row-level security for multi-tenant isolation
ALTER TABLE learners ENABLE ROW LEVEL SECURITY;

CREATE POLICY learner_isolation ON learners
  FOR ALL
  TO langtutor_app
  USING (learner_id = current_setting('app.learner_id')::uuid);
```

## Monitoring & Observability

### 1. Health Checks

```python
# health.py
from flask import Blueprint, jsonify
from sqlalchemy import text
import redis

health_bp = Blueprint('health', __name__)

@health_bp.route('/health')
def health_check():
    checks = {
        'api': {'status': 'healthy'},
        'database': check_database(),
        'redis': check_redis(),
        'disk_space': check_disk()
    }
    
    overall_status = 'healthy' if all(
        c['status'] == 'healthy' for c in checks.values()
    ) else 'unhealthy'
    
    return jsonify({
        'status': overall_status,
        'checks': checks,
        'timestamp': datetime.utcnow().isoformat()
    }), 200 if overall_status == 'healthy' else 503

def check_database():
    try:
        db.session.execute(text('SELECT 1'))
        return {'status': 'healthy'}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}

def check_redis():
    try:
        redis_client.ping()
        return {'status': 'healthy'}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}
```

### 2. Metrics & Logging

```python
# monitoring.py
from prometheus_flask_exporter import PrometheusMetrics
import structlog

# Prometheus metrics
metrics = PrometheusMetrics(app)

# Counter: total requests
metrics.info('app_info', 'Application info', version='1.0.0')

# Histogram: request latency
metrics.histogram(
    'request_latency_seconds',
    'Request latency',
    labels={'endpoint': lambda: request.endpoint}
)

# Gauge: active learners
metrics.gauge(
    'active_learners',
    'Number of active learners'
)

# Structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

log = structlog.get_logger()
log.info("api_request", endpoint='/api/v1/lessons', learner_id='uuid')
```

### 3. Alerting

Configure alerts for:
- API error rate > 5%
- Response time p95 > 1s
- Database connections > 80% pool
- Redis latency > 100ms
- Disk space < 20%
- Unsuccessful health checks

## Scaling Strategy

### Horizontal Scaling

```yaml
# Kubernetes Deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: langtutor-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: langtutor-api
  template:
    metadata:
      labels:
        app: langtutor-api
    spec:
      containers:
      - name: api
        image: langtutor-api:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
apiVersion: v1
kind: Service
metadata:
  name: langtutor-api-service
spec:
  selector:
    app: langtutor-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Database Scaling

- **Read Replicas**: Offload read queries
- **Connection Pooling**: PgBouncer for connection management
- **Partitioning**: Partition large tables (srs_review_history) by date
- **Indexing**: Ensure all foreign keys and query patterns are indexed

### Caching Strategy

```python
# cache.py
from functools import wraps
import redis
import hashlib

def cache_result(ttl=3600, key_prefix="api"):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Generate cache key
            key_parts = [key_prefix, f.__name__] + [
                str(arg) for arg in args
            ] + [
                f"{k}={v}" for k, v in sorted(kwargs.items())
            ]
            cache_key = ":".join(key_parts)
            
            # Try cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # Execute and cache
            result = f(*args, **kwargs)
            redis_client.setex(
                cache_key,
                ttl,
                json.dumps(result)
            )
            return result
        return wrapper
    return decorator

# Usage
@cache_result(ttl=7200, key_prefix="lesson")
def get_lesson(lesson_id):
    return Lesson.query.get(lesson_id)
```

## Deployment Strategies

### Blue-Green Deployment

1. Deploy new version to "green" environment
2. Run smoke tests against green
3. Switch traffic from blue to green
4. Keep blue for quick rollback

```bash
# Deploy green
kubectl apply -f deployment-green.yaml

# Verify
kubectl rollout status deployment/langtutor-api-green

# Switch traffic (update service selector)
kubectl patch service langtutor-api -p '{"spec":{"selector":{"version":"green"}}}'
```

### Canary Deployment

1. Deploy new version to 10% of instances
2. Monitor metrics for 15-30 minutes
3. If successful, gradually increase to 50%, then 100%

```yaml
# Canary with Istio
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: langtutor-api
spec:
  http:
  - match:
    - headers:
        x-canary:
          exact: "true"
    route:
    - destination:
        host: langtutor-api
        subset: v2
      weight: 100
  - route:
    - destination:
        host: langtutor-api
        subset: v1
      weight: 90
    - destination:
        host: langtutor-api
        subset: v2
      weight: 10
```

## Backup & Disaster Recovery

### Database Backup

```bash
# Daily backup with cron
0 2 * * * pg_dump -U user -d langtutor -F c -f /backups/langtutor_$(date +\%Y\%m\%d).dump

# Retention policy
find /backups -name "langtutor_*.dump" -mtime +30 -delete

# Upload to S3
aws s3 sync /backups s3://langtutor-backups/db
```

### Disaster Recovery Plan

1. **RTO**: 4 hours (maximum downtime acceptable)
2. **RPO**: 1 hour (maximum data loss acceptable)
3. **Backup Frequency**: Database every 1 hour, artifacts every deployment
4. **Testing**: Monthly restoration drills

## Troubleshooting

### Common Issues

**High Memory Usage**
```bash
# Check container memory
docker stats

# Profile Python memory
python -m memory_profiler app.py
```

**Slow Database Queries**
```sql
-- Enable slow query log
ALTER SYSTEM SET log_min_duration_statement = 1000;

-- Check query stats
SELECT query, calls, mean_exec_time
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;
```

**Redis Connection Issues**
```bash
# Check Redis connections
redis-cli INFO clients

# Monitor Redis commands
redis-cli MONITOR
```

## Support & Maintenance

- **Monitoring**: 24/7 with PagerDuty/on-call rotation
- **Patch Management**: Monthly security patches
- **Updates**: Quarterly minor updates, annual major version upgrades
- **Documentation**: Keep deployment guide updated with each release

For additional support, refer to the main API documentation or contact the operations team.
