# DEPLOYMENT GUIDE

## 📋 Sommaire
1. [Déploiement local](#local-dev)
2. [Déploiement staging](#staging)
3. [Déploiement production](#production)
4. [Scaling et performance](#scaling)
5. [Monitoring et logs](#monitoring)

---

## Local Development {#local-dev}

### Quickstart

```bash
# 1. Cloner le projet
git clone <repo> partner-content-ingestion
cd partner-content-ingestion

# 2. Initialiser les variables
cp .env.example .env

# 3. Démarrer les services
docker-compose up --build

# 4. En parallèle, dans un autre terminal
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser  # Optional

# 5. Tester
curl http://localhost:8000/api/shows/
```

### Commandes utiles

```bash
# Lancer les migrations
docker-compose exec web python manage.py migrate

# Créer un superuser Django
docker-compose exec web python manage.py createsuperuser

# Lancer les tests
docker-compose exec web pytest -v

# Déclencher l'ingestion manuellement
docker-compose exec celery celery -A app call app.ingestion.tasks.ingest_tvmaze_shows

# Voir les logs en temps réel
docker-compose logs -f web
docker-compose logs -f celery

# Arrêter les services
docker-compose down

# Arrêter et supprimer les volumes
docker-compose down -v
```

---

## Staging Deployment {#staging}

### Prérequis
- AWS RDS PostgreSQL (ou autre)
- AWS ElastiCache Redis (ou autre)
- AWS ECS ou EC2
- SSL/HTTPS configured

### Steps

#### 1. Build and push to registry

```bash
# Configurer AWS ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456.dkr.ecr.us-east-1.amazonaws.com

# Build
docker build -f docker/Dockerfile -t content-ingestion:staging .

# Tag
docker tag content-ingestion:staging \
  123456.dkr.ecr.us-east-1.amazonaws.com/content-ingestion:staging

# Push
docker push 123456.dkr.ecr.us-east-1.amazonaws.com/content-ingestion:staging
```

#### 2. Update environment

```bash
# .env.staging
DEBUG=False
SECRET_KEY=<generate-new-random-key>
ALLOWED_HOSTS=staging.content-ingestion.com

DB_ENGINE=django.db.backends.postgresql
DB_NAME=content_ingestion_staging
DB_USER=postgres
DB_PASSWORD=<strong-password>
DB_HOST=content-db-staging.c.amazonaws.com
DB_PORT=5432

REDIS_URL=redis://content-redis-staging.cache.amazonaws.com:6379/0
REDIS_CACHE_URL=redis://content-redis-staging.cache.amazonaws.com:6379/1

CELERY_BROKER_URL=redis://content-redis-staging.cache.amazonaws.com:6379/0
CELERY_RESULT_BACKEND=redis://content-redis-staging.cache.amazonaws.com:6379/0

LOG_LEVEL=DEBUG
```

#### 3. Deploy with docker-compose (staging server)

```bash
# SSH to staging server
ssh ec2-user@staging.content-ingestion.com

# Clone and setup
git clone <repo>
cd partner-content-ingestion
cp .env.staging .env

# Start services
docker-compose -f docker-compose.yml up -d

# Verify
docker-compose logs -f web
curl https://staging.content-ingestion.com/api/shows/
```

---

## Production Deployment {#production}

### High-Availability Setup

```
┌─────────────────────────────────────────────────────────┐
│                    Cloudflare/CDN                       │
└────────────┬────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────┐
│              Application Load Balancer (ALB)            │
└───────────┬─────────────────────────────────────────────┘
            │
    ┌───────┴──────────────┬─────────────────┐
    │                      │                 │
 ┌──▼──┐              ┌──▼──┐           ┌──▼──┐
 │ ECS │              │ ECS │           │ ECS │
 │Task1│              │Task2│           │Task3│
 └──┬──┘              └──┬──┘           └──┬──┘
    │                  │                 │
    └──────────────────┼─────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
    ┌───▼──────┐              ┌──────▼───┐
    │ RDS      │              │Elasticache
    │PostgreSQL│              │Redis
    └──────────┘              └──────────┘
```

### 1. Database Setup (AWS RDS)

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier content-ingestion-prod \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --allocated-storage 100 \
  --storage-type gp3 \
  --master-username postgres \
  --master-user-password <secure-password> \
  --db-name content_ingestion_prod \
  --publicly-accessible false \
  --backup-retention-period 30 \
  --multi-az true \
  --enable-iam-database-authentication true

# Get endpoint
aws rds describe-db-instances --db-instance-identifier content-ingestion-prod
```

### 2. Redis Setup (AWS ElastiCache)

```bash
# Create Redis cluster
aws elasticache create-replication-group \
  --replication-group-description "Content Ingestion Redis" \
  --replication-group-id content-ingestion-redis \
  --engine redis \
  --engine-version 7.0 \
  --cache-node-type cache.t3.medium \
  --num-cache-clusters 2 \
  --automatic-failover enabled \
  --at-rest-encryption-enabled \
  --transit-encryption-enabled
```

### 3. ECR Repository

```bash
# Create ECR repository
aws ecr create-repository \
  --repository-name content-ingestion \
  --encryption-configuration encryptionType=AES256 \
  --image-scan-on-push true
```

### 4. ECS Task Definition

Create `ecs-task-definition.json`:

```json
{
  "family": "content-ingestion",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "content-ingestion-web",
      "image": "123456.dkr.ecr.us-east-1.amazonaws.com/content-ingestion:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "hostPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "DEBUG", "value": "False"},
        {"name": "LOG_LEVEL", "value": "INFO"}
      ],
      "secrets": [
        {
          "name": "SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456:secret:content-ingestion-SECRET_KEY"
        },
        {
          "name": "DB_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456:secret:content-ingestion-DB_PASSWORD"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/content-ingestion",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/api/shows/ || exit 1"],
        "interval": 30,
        "timeout": 10,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

### 5. Deploy ECS Service

```bash
# Register task definition
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json

# Create ECS service
aws ecs create-service \
  --cluster content-ingestion-prod \
  --service-name content-ingestion-web \
  --task-definition content-ingestion:1 \
  --desired-count 3 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-zzz],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=content-ingestion-web,containerPort=8000"
```

### 6. Run migrations in production

```bash
# Run one-off task for migrations
aws ecs run-task \
  --cluster content-ingestion-prod \
  --task-definition content-ingestion:1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx]}" \
  --overrides '{
    "containerOverrides": [
      {
        "name": "content-ingestion-web",
        "command": ["python", "manage.py", "migrate"]
      }
    ]
  }'
```

---

## Scaling et Performance {#scaling}

### Horizontal Scaling

```bash
# Scale web service to 5 instances
aws ecs update-service \
  --cluster content-ingestion-prod \
  --service content-ingestion-web \
  --desired-count 5

# Scale Celery workers separately
aws ecs create-service \
  --cluster content-ingestion-prod \
  --service-name content-ingestion-celery \
  --task-definition content-ingestion-celery:1 \
  --desired-count 2 \
  --launch-type FARGATE
```

### Performance Tuning

```python
# In settings.py for production:

# Database connection pooling
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'CONN_MAX_AGE': 600,  # Connection reuse
        'OPTIONS': {
            'connect_timeout': 10,
        }
    }
}

# Cache optimization
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://...',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.ShardClient',
            'PARSER_KWARGS': {'ignore_decode_errors': True},
        }
    }
}

# Celery optimization
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_MAX_TASKS_PER_CHILD = 1000
```

---

## Monitoring et Logs {#monitoring}

### CloudWatch Logs

```bash
# View logs
aws logs tail /ecs/content-ingestion --follow

# Create alarms for errors
aws cloudwatch put-metric-alarm \
  --alarm-name content-ingestion-error-rate \
  --metric-name Errors \
  --namespace AWS/ECS \
  --statistic Sum \
  --period 300 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold
```

### Application Monitoring

```bash
# Install Sentry for error tracking
pip install sentry-sdk

# Add to Django settings
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="https://key@sentry.io/project",
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    environment="production"
)
```

### Database Monitoring

```bash
# Connect to RDS
PGPASSWORD=<password> psql -h content-ingestion-prod.c.amazonaws.com \
  -U postgres -d content_ingestion_prod

# Monitor slow queries
SELECT query, calls, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
```

---

## Backup and Disaster Recovery

```bash
# Enable RDS automated backups
aws rds modify-db-instance \
  --db-instance-identifier content-ingestion-prod \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00"

# Export snapshot to S3
aws rds start-export-task \
  --export-task-identifier content-ingestion-backup-2025-01-01 \
  --source-arn arn:aws:rds:us-east-1:123456:db:content-ingestion-prod \
  --s3-bucket-name content-ingestion-backups \
  --iam-role-arn arn:aws:iam::123456:role/RDSExportRole
```

---

## Rollback Strategy

```bash
# Keep previous task definition versions
aws ecs describe-task-definition --task-definition content-ingestion:1

# Rollback to previous version
aws ecs update-service \
  --cluster content-ingestion-prod \
  --service content-ingestion-web \
  --task-definition content-ingestion:2  # Previous version
```

---

## Security Checklist

- [ ] Enable WAF on ALB
- [ ] Enable VPC Flow Logs
- [ ] Rotate secrets regularly
- [ ] Enable S3 versioning for backups
- [ ] Configure security groups (restrictive ingress)
- [ ] Enable database encryption at rest
- [ ] Enable HTTPS/TLS for all traffic
- [ ] Set up VPN for admin access
- [ ] Regular security audits
- [ ] DDoS protection (AWS Shield)
