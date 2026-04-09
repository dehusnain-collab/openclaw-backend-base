# OpenClaw Backend Base - API Examples

## 📡 API Base URL
```
http://localhost:8000
```

## 🔐 Authentication Examples

### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "is_active": true,
    "is_verified": false,
    "is_superuser": false,
    "email_notifications": true,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z",
    "last_login": null
  },
  "tokens": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

### 2. User Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

**Response:** Same structure as signup response.

### 3. Refresh Access Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 4. Get Current User Profile
```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "is_verified": false,
  "is_superuser": false,
  "email_notifications": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "last_login": "2024-01-15T11:30:00Z"
}
```

## 👥 User Management Examples

### 1. List Users (Admin Only)
```bash
curl -X GET "http://localhost:8000/api/v1/users/?page=1&size=20" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response:**
```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "username": "johndoe",
      "full_name": "John Doe",
      "is_active": true,
      "is_verified": false,
      "is_superuser": false,
      "email_notifications": true,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z",
      "last_login": "2024-01-15T11:30:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "size": 20,
  "pages": 1
}
```

### 2. Get User by ID
```bash
curl -X GET http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response:** Same as user profile response.

### 3. Update User Profile
```bash
curl -X PUT http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Updated",
    "bio": "Software developer passionate about open source."
  }'
```

**Response:** Updated user profile.

### 4. Delete User Account
```bash
curl -X DELETE http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response:**
```json
{
  "success": true,
  "message": "User deleted successfully",
  "user_id": 1
}
```

## 🏥 System Health Examples

### 1. Health Check
```bash
curl -X GET http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "openclaw-backend",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "checks": {
    "database": {
      "status": "healthy",
      "message": "Database connection OK"
    },
    "redis": {
      "status": "healthy",
      "message": "Redis connection OK"
    }
  }
}
```

### 2. System Information
```bash
curl -X GET http://localhost:8000/info
```

**Response:**
```json
{
  "service": "OpenClaw Backend API",
  "version": "1.0.0",
  "environment": "development",
  "debug": true,
  "api_prefix": "/api/v1",
  "database_url": "postgresql+asyncpg://postgres:***@localhost:5432/openclaw_db",
  "redis_url": "redis://localhost:6379/0",
  "celery_broker": "redis://localhost:6379/1",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## 🐳 Docker Compose Examples

### 1. Start All Services
```bash
docker-compose up -d
```

### 2. View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f celery_worker
```

### 3. Stop Services
```bash
docker-compose down
```

### 4. Restart Specific Service
```bash
docker-compose restart app
```

## 🔧 Celery Task Examples

### 1. Monitor Celery Worker
```bash
# Inside Docker container
docker-compose exec celery_worker celery -A app.core.celery_app.celery_app status

# View worker logs
docker-compose logs -f celery_worker
```

### 2. Check Celery Beat (Scheduled Tasks)
```bash
docker-compose logs -f celery_beat
```

### 3. View Task Results in Redis
```bash
docker-compose exec redis redis-cli keys "celery-task-meta-*"
```

## 🧪 Testing with Python

### 1. Python Script Example
```python
import httpx
import asyncio

async def test_api():
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        # Test health endpoint
        response = await client.get(f"{base_url}/health")
        print(f"Health check: {response.status_code}")
        print(response.json())
        
        # Test signup
        signup_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPass123!",
            "full_name": "Test User"
        }
        
        response = await client.post(
            f"{base_url}/api/v1/auth/signup",
            json=signup_data
        )
        
        if response.status_code == 201:
            data = response.json()
            token = data["tokens"]["access_token"]
            print(f"User created: {data['user']['email']}")
            
            # Test authenticated endpoint
            headers = {"Authorization": f"Bearer {token}"}
            response = await client.get(
                f"{base_url}/api/v1/auth/me",
                headers=headers
            )
            print(f"Profile: {response.json()}")

if __name__ == "__main__":
    asyncio.run(test_api())
```

### 2. Using curl with Script
```bash
#!/bin/bash

# Test script using curl
BASE_URL="http://localhost:8000"

echo "Testing OpenClaw Backend API..."

# Health check
echo "1. Health check:"
curl -s "$BASE_URL/health" | jq .

# Create test user
echo "2. Creating test user..."
RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test_'$(date +%s)'@example.com",
    "username": "testuser_'$(date +%s)'",
    "password": "TestPass123!",
    "full_name": "Test User"
  }')

echo "$RESPONSE" | jq .
```

## 🔍 Debugging Tips

### 1. Check Redis Cache
```bash
# Connect to Redis
docker-compose exec redis redis-cli

# View all cache keys
keys *

# View specific cache pattern
keys "user:*"
keys "users:list:*"

# Get cache value
GET "user:1"
```

### 2. Check Database
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U postgres -d openclaw_db

# List tables
\dt

# Query users
SELECT * FROM users;
```

### 3. View Application Logs
```bash
# Real-time logs
docker-compose logs -f --tail=100 app

# Specific log level
docker-compose logs app | grep "ERROR"
```

### 4. API Documentation
Open in browser: `http://localhost:8000/docs`

## 🚨 Error Examples

### 1. Invalid Credentials
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "wrong@example.com", "password": "wrong"}'
```

**Response:**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid email or password",
    "type": "AuthenticationError"
  }
}
```

### 2. Rate Limit Exceeded
```bash
# Make too many requests quickly
for i in {1..20}; do
  curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email": "test@example.com", "password": "test"}'
  echo "Request $i"
done
```

**Response:**
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT",
    "message": "Rate limit exceeded",
    "type": "RateLimitError"
  }
}
```

### 3. Invalid Token
```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer invalid.token.here"
```

**Response:**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_TOKEN",
    "message": "Invalid or expired token",
    "type": "AuthenticationError"
  }
}
```

## 📊 Monitoring Endpoints

### 1. Request Timing
All responses include `X-Process-Time` header showing request processing time in seconds.

### 2. Cache Headers
Cached endpoints include `Cache-Control` headers.

### 3. Rate Limit Headers
When rate limited, response includes `Retry-After` header.

---

**Note:** Replace `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` with actual JWT tokens from your API responses.