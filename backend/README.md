# 🌅 Quiet Time App - Backend API

A robust, scalable FastAPI backend for the Quiet Time spiritual growth application. This RESTful API provides comprehensive functionality for user management, journaling, goal tracking, Bible reading, and analytics.

![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0.23-red)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [API Documentation](#-api-documentation)
- [Quick Start](#-quick-start)
- [Development Setup](#-development-setup)
- [Database Schema](#-database-schema)
- [Authentication](#-authentication)
- [Environment Variables](#-environment-variables)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [API Endpoints](#-api-endpoints)
- [Contributing](#-contributing)

## ✨ Features

### 🔐 Authentication & Authorization
- **JWT-based Authentication** with access and refresh tokens
- **OAuth2 Password Flow** with secure password hashing
- **User Registration & Login** with email/username validation
- **Token Refresh** mechanism for seamless user experience
- **Password Security** using bcrypt with salt rounds

### 📊 Core Functionality
- **User Management** - Complete CRUD operations for user profiles
- **Journal System** - Rich text journaling with attachments and audio
- **Goal Tracking** - Set and monitor spiritual growth goals
- **Bible Reading** - Track daily Bible reading progress
- **Session Management** - Log and track quiet time sessions
- **Analytics Dashboard** - Comprehensive user statistics and insights

### 🏗️ Technical Features
- **RESTful API Design** following OpenAPI 3.0 standards
- **Database Migrations** with Alembic for schema versioning
- **File Upload Support** with AWS S3 integration
- **Background Tasks** with Celery and Redis
- **CORS Configuration** for cross-origin requests
- **Static File Serving** for uploaded content
- **Comprehensive Error Handling** with detailed HTTP status codes

## 🏗️ Architecture

```
quiet-time-app/backend/
├── app/
│   ├── api/v1/           # API route handlers
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── users.py      # User management
│   │   ├── journal.py    # Journal operations
│   │   ├── goals.py      # Goal tracking
│   │   ├── sessions.py   # Session management
│   │   ├── bible.py      # Bible reading
│   │   └── analytics.py  # Dashboard analytics
│   ├── core/             # Core configuration
│   │   ├── config.py     # Environment settings
│   │   ├── database.py   # Database connection
│   │   └── security.py   # Security utilities
│   ├── models/           # SQLAlchemy models
│   │   ├── user.py       # User model
│   │   ├── journal_entry.py # Journal model
│   │   ├── goal.py       # Goal model
│   │   ├── session.py    # Session model
│   │   └── bible_reading.py # Bible reading model
│   ├── schemas/          # Pydantic schemas
│   │   ├── user.py       # User schemas
│   │   ├── journal.py    # Journal schemas
│   │   ├── goal.py       # Goal schemas
│   │   └── token.py      # Token schemas
│   ├── services/         # Business logic layer
│   └── utils/            # Utility functions
├── alembic/              # Database migrations
├── uploads/              # File upload directory
├── main.py              # FastAPI application entry point
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
└── alembic.ini         # Alembic configuration
```

## 🛠️ Tech Stack

### Core Framework
- **FastAPI 0.104.1** - Modern, fast web framework for building APIs
- **Python 3.11+** - High-level programming language
- **Uvicorn** - ASGI server for production deployment

### Database & ORM
- **PostgreSQL 15** - Robust, open-source relational database
- **SQLAlchemy 2.0.23** - Python SQL toolkit and ORM
- **Alembic 1.13.0** - Database migration tool
- **psycopg2-binary** - PostgreSQL adapter for Python

### Authentication & Security
- **python-jose[cryptography]** - JWT token handling
- **bcrypt 4.1.2** - Password hashing
- **passlib 1.7.4** - Password hashing library
- **python-multipart** - File upload support

### Background Tasks & Caching
- **Celery 5.3.4** - Distributed task queue
- **Redis 5.0.1** - In-memory data structure store

### Cloud & Storage
- **boto3** - AWS SDK for Python (S3 integration)

### Development & Testing
- **pytest 7.4.3** - Testing framework
- **python-dotenv** - Environment variable management

## 📚 API Documentation

The API provides comprehensive interactive documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- PostgreSQL 15+
- Redis (for background tasks)
- Docker & Docker Compose (optional)

### Using Docker (Recommended)

1. **Clone and navigate to backend**
   ```bash
   cd quiet-time-app/backend
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose -f ../../docker-compose.dev.yml up --build
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs

### Local Development

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database and other settings
   ```

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start the development server**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## 🗄️ Database Schema

### Core Entities

#### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    first_name VARCHAR,
    last_name VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    timezone VARCHAR,
    preferences JSONB DEFAULT '{}'
);
```

#### Journal Entries Table
```sql
CREATE TABLE journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id UUID REFERENCES sessions(id),
    title VARCHAR,
    content TEXT,
    experience_type VARCHAR,
    date DATE NOT NULL,
    tags JSONB DEFAULT '[]',
    attachments JSONB DEFAULT '[]',
    audio_url VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### Goals Table
```sql
CREATE TABLE goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    title VARCHAR NOT NULL,
    description TEXT,
    type VARCHAR NOT NULL,
    target_value INTEGER,
    current_value INTEGER DEFAULT 0,
    start_date DATE,
    end_date DATE,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Database Migrations

The project uses Alembic for database schema management:

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history
```

## 🔐 Authentication

The API uses JWT-based authentication with the following flow:

### 1. User Registration
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "secure_password",
  "first_name": "John",
  "last_name": "Doe"
}
```

### 2. User Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=secure_password
```

### 3. Token Response
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 900
}
```

### 4. Using Access Token
```http
GET /api/v1/users/me
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### 5. Token Refresh
```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## 🔧 Environment Variables

Create a `.env` file in the backend directory:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/quiet_time_app

# Security
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# AWS Configuration (Optional)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_S3_BUCKET=your-s3-bucket-name
AWS_S3_REGION=us-east-1

# Redis Configuration (for Celery)
REDIS_URL=redis://localhost:6379/0

# Application Settings
DEBUG=True
ENVIRONMENT=development
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

### Test Structure

```
tests/
├── conftest.py          # Test configuration and fixtures
├── test_auth.py         # Authentication tests
├── test_users.py        # User management tests
├── test_journal.py      # Journal functionality tests
├── test_goals.py        # Goal tracking tests
├── test_sessions.py     # Session management tests
└── test_analytics.py    # Analytics tests
```

### Example Test

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_user_registration():
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword",
        "first_name": "Test",
        "last_name": "User"
    })
    assert response.status_code == 200
    assert "id" in response.json()
```

## 🚀 Deployment

### Production Deployment with Docker

1. **Build production image**
   ```bash
   docker build -t quiet-time-backend:latest .
   ```

2. **Run with environment variables**
   ```bash
   docker run -d \
     --name quiet-time-backend \
     -p 8000:8000 \
     -e DATABASE_URL=postgresql://user:pass@db:5432/dbname \
     -e SECRET_KEY=your-secret-key \
     quiet-time-backend:latest
   ```

### Environment-Specific Configurations

#### Development
- Hot reloading enabled
- Debug mode on
- Local database connection
- Detailed error messages

#### Production
- Optimized for performance
- Production database
- Error logging
- Health checks
- SSL termination ready

### Health Checks

The API provides health check endpoints:

```http
GET /health
GET /api/v1/health
```

## 📡 API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - User registration
- `POST /login` - User login
- `POST /refresh` - Refresh access token
- `POST /logout` - User logout

### Users (`/api/v1/users`)
- `GET /me` - Get current user profile
- `PUT /me` - Update user profile
- `DELETE /me` - Delete user account
- `GET /{user_id}` - Get user by ID (admin)

### Journal (`/api/v1/journal`)
- `GET /` - List user's journal entries
- `POST /` - Create new journal entry
- `GET /{entry_id}` - Get specific journal entry
- `PUT /{entry_id}` - Update journal entry
- `DELETE /{entry_id}` - Delete journal entry

### Goals (`/api/v1/goals`)
- `GET /` - List user's goals
- `POST /` - Create new goal
- `GET /{goal_id}` - Get specific goal
- `PUT /{goal_id}` - Update goal
- `DELETE /{goal_id}` - Delete goal
- `POST /{goal_id}/progress` - Update goal progress

### Sessions (`/api/v1/sessions`)
- `GET /` - List user's sessions
- `POST /` - Create new session
- `GET /{session_id}` - Get specific session
- `PUT /{session_id}` - Update session
- `DELETE /{session_id}` - Delete session

### Bible Reading (`/api/v1/bible`)
- `GET /reading` - Get user's Bible reading history
- `POST /reading` - Log Bible reading
- `GET /reading/{reading_id}` - Get specific reading entry
- `PUT /reading/{reading_id}` - Update reading entry

### Analytics (`/api/v1/analytics`)
- `GET /dashboard` - Get dashboard statistics
- `GET /streaks` - Get user's streak data
- `GET /progress` - Get progress analytics
- `GET /insights` - Get personalized insights

## 🤝 Contributing

### Development Workflow

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make your changes**
4. **Write tests for new functionality**
5. **Run the test suite**
   ```bash
   pytest
   ```
6. **Commit your changes**
   ```bash
   git commit -m 'Add amazing feature'
   ```
7. **Push to your branch**
   ```bash
   git push origin feature/amazing-feature
   ```
8. **Open a Pull Request**

### Code Standards

- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Write comprehensive docstrings for all functions and classes
- Maintain test coverage above 80%
- Use meaningful commit messages following conventional commits

### API Design Principles

- Follow RESTful conventions
- Use appropriate HTTP status codes
- Implement proper error handling
- Provide comprehensive API documentation
- Use consistent naming conventions
- Implement proper pagination for list endpoints

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](../../LICENSE) file for details.

## 🆘 Support

For support and questions:

- **Documentation**: Check the API docs at `/docs`
- **Issues**: Open an issue on GitHub
- **Message**: pls send me on [Linkedin](http://linkedin.com/in/victor-adedeji) or [X](http://x.com/obigvee)

## 🔄 Changelog

### Version 1.0.0
- Initial release
- User authentication and management
- Journal system with rich text support
- Goal tracking and progress monitoring
- Bible reading integration
- Analytics dashboard
- File upload support
- Background task processing

---

**Built with ❤️ for spiritual growth and community**
