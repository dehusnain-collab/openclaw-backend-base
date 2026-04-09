# OpenClaw Backend Base

A production-grade FastAPI backend with Redis integration and Celery background job queue system.

## 🚀 Features

- **FastAPI** with async/await support
- **PostgreSQL** with async SQLAlchemy ORM
- **Redis** for caching and session management
- **Celery** for background task processing
- **JWT-based authentication** with refresh tokens
- **Clean architecture** with separation of concerns
- **Docker Compose** for easy deployment
- **Structured logging** with JSON formatting
- **Comprehensive error handling**
- **Rate limiting** and security middleware
- **Health checks** and monitoring endpoints

## 📁 Project Structure

```
app/
├── main.py                 # FastAPI application entry point
├── core/                   # Core configuration and utilities
│   ├── config.py          # Pydantic settings
│   ├── security.py        # JWT and password utilities
│   ├── logging.py         # Structured logging setup
│   ├── middleware.py      # Request middleware
│   └── celery_app.py      # Celery configuration
├── api/v1/routes/         # API endpoints
│   ├── auth_routes.py     # Authentication endpoints
│   └── user_routes.py     # User management endpoints
├── models/                # SQLAlchemy models
│   └── user_model.py      # User model
├── schemas/               # Pydantic schemas
│   ├── user_schema.py     # User request/response schemas
│   └── auth_schema.py     # Authentication schemas
├── services/              # Business logic layer
│   ├── user_service.py    # User operations
│   └── auth_service.py    # Authentication operations
├── repository/            # Data access layer
│   └── user_repository.py # User database operations
├── db/                    # Database configuration
│   ├── base.py           # Base model class
│   └── session.py        # Database session management
├── tasks/                 # Celery background tasks
│   ├── email_tasks.py    # Email sending tasks
│   ├── background_tasks.py # System maintenance tasks
│   └── worker.py         # Celery worker entry point
├── utils/                 # Utility functions
│   ├── redis_client.py   # Redis async client
│   └── helpers.py        # Helper functions
└── exceptions/           # Custom exceptions
    ├── custom_exceptions.py # Exception classes
    └── handlers.py       # Exception handlers
```

## 🛠️ Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 15+
- Redis 7+

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Copy environment variables
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### 2. Using Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 3. Manual Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start services manually
docker-compose up -d postgres redis

# Run database migrations (Alembic setup needed)
# For now, the app will create tables on first run

# Start FastAPI application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery worker (in another terminal)
celery -A app.core.celery_app.celery_app worker --loglevel=info

# Start Celery beat (for periodic tasks)
celery -A app.core.celery_app.celery_app beat --loglevel=info
```

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/signup` - User registration
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user

### Users
- `GET /api/v1/users/` - List users (admin only)
- `GET /api/v1/users/{id}` - Get user by ID
- `PUT /api/v1/users/{id}` - Update user
- `DELETE /api/v1/users/{id}` - Delete user

### System
- `GET /health` - Health check
- `GET /info` - System information

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | `postgresql+asyncpg://postgres:password@localhost:5432/openclaw_db` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `JWT_SECRET_KEY` | JWT signing secret | `your-super-secret-jwt-key-change-this-in-production` |
| `JWT_ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiry | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token expiry | `7` |
| `CELERY_BROKER_URL` | Celery broker URL | `redis://localhost:6379/1` |
| `CELERY_RESULT_BACKEND` | Celery result backend | `redis://localhost:6379/2` |
| `DEBUG` | Debug mode | `True` |
| `ENVIRONMENT` | Environment name | `development` |
| `API_V1_PREFIX` | API prefix | `/api/v1` |

## 🎯 Key Features Explained

### Redis Caching
- User list and user details are cached with configurable TTL
- Automatic cache invalidation on updates
- Async Redis client with connection pooling

### Celery Tasks
- **Email tasks**: Welcome emails, password reset, notifications
- **Background tasks**: Health checks, cleanup, statistics
- **Retry logic**: Automatic retry with exponential backoff
- **Rate limiting**: Configurable rate limits for bulk operations

### Authentication & Authorization
- JWT tokens with access/refresh pattern
- Password hashing with bcrypt
- Role-based access control (user/admin)
- Token blacklisting capability (extensible)

### Error Handling
- Custom exception hierarchy
- Structured error responses
- Comprehensive logging
- Graceful degradation

## 🐳 Docker Services

| Service | Port | Description |
|---------|------|-------------|
| `app` | 8000 | FastAPI application |
| `postgres` | 5432 | PostgreSQL database |
| `redis` | 6379 | Redis cache and broker |
| `celery_worker` | - | Celery worker for tasks |
| `celery_beat` | - | Celery beat for periodic tasks |

## 📊 Monitoring

### Health Checks
```bash
curl http://localhost:8000/health
```

### System Info
```bash
curl http://localhost:8000/info
```

### Redis Monitoring
```bash
# Connect to Redis CLI
docker-compose exec redis redis-cli

# Monitor Redis operations
docker-compose exec redis redis-cli monitor
```

### Celery Monitoring
```bash
# Check Celery worker status
docker-compose exec celery_worker celery -A app.core.celery_app.celery_app status

# View task results
docker-compose exec redis redis-cli keys "celery-task-meta-*"
```

## 🔒 Security Considerations

1. **Change default passwords** in `.env` file
2. **Use HTTPS** in production
3. **Implement rate limiting** for public endpoints
4. **Regularly update dependencies**
5. **Monitor logs** for suspicious activity
6. **Use environment-specific configurations**
7. **Implement proper CORS** for your frontend domains

## 🧪 Testing

```bash
# Run tests (test suite to be implemented)
pytest tests/

# Test API endpoints
curl -X POST http://localhost:8000/api/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"Test123!"}'
```

## 📈 Scaling Considerations

1. **Database**: Consider connection pooling and read replicas
2. **Redis**: Use Redis Cluster for high availability
3. **Celery**: Scale workers horizontally based on queue load
4. **API**: Use load balancer and multiple app instances
5. **Monitoring**: Implement APM and logging aggregation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed information

---

**Built with ❤️ for the OpenClaw community**