# Task Manager Backend

## Project Overview

A backend service for managing users, tasks, and task comments using FastAPI, PostgreSQL, SQLAlchemy, and JWT authentication.

The project includes authentication, Google OAuth login, role-based access control (RBAC), task management, comments, pagination, and API documentation.

## API Endpoints

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/api/v1/health` | Health check |
| GET | `/test-db` | Test database connection |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/auth/google/login` | Google login |
| GET | `/api/v1/auth/google/callback` | Google OAuth callback |

### Users

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/users/me` | Get current user profile |
| GET | `/api/v1/users` | Get all users |
| GET | `/api/v1/users/{user_id}` | Get user by ID |

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/tasks` | Create task |
| GET | `/api/v1/tasks` | Get tasks |
| GET | `/api/v1/tasks/search` | Search tasks |
| GET | `/api/v1/tasks/{task_id}` | Get task by ID |
| PUT | `/api/v1/tasks/{task_id}` | Update task |
| PATCH | `/api/v1/tasks/{task_id}` | Partially update task |
| DELETE | `/api/v1/tasks/{task_id}` | Delete task |

### Comments

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/tasks/{task_id}/comments` | Create comment |
| GET | `/api/v1/tasks/{task_id}/comments` | Get task comments |
| GET | `/api/v1/tasks/{task_id}/comments/{comment_id}` | Get comment by ID |
| DELETE | `/api/v1/tasks/{task_id}/comments/{comment_id}` | Delete comment |

### Export and Jobs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/tasks/export` | Create export request |
| GET | `/api/v1/jobs/{job_id}` | Get job status |

## Tech Stack

- **Python** – Programming language
- **FastAPI** – Backend framework
- **PostgreSQL** – Relational database
- **SQLAlchemy** – ORM
- **Alembic** – Database migrations
- **Pydantic** – Data validation
- **JWT** – Authentication
- **OAuth 2.0** – Google login
- **Docker & Docker Compose** – Containerization
- **uv** – Python package and project management
- **pytest** – Unit testing

## Setup and Installation

### Prerequisites

- Python 3.12+
- uv
- Docker
- Git

### 1. Clone the repository

```bash
git clone <repository-url>
cd task-manager-backend-design
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root and configure the required environment variables.

### 4. Start PostgreSQL

```bash
docker compose -f docker/compose.yaml up -d
```

### 5. Apply database migrations

```bash
uv run alembic upgrade head
```

### 6. Run the application

```bash
uv run uvicorn app.main:app --reload --app-dir src
```

The application will run at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI automatically provides interactive API documentation.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **OpenAPI Specification:** `openapi/openapi.yaml`

## Architecture

The application follows a layered backend architecture:

- **API Layer:** Handles HTTP requests and responses.
- **Authentication & Authorization:** JWT authentication, Google OAuth, and role-based access control.
- **Schema Layer:** Pydantic schemas for validation and serialization.
- **Service/Logic Layer:** Application business logic.
- **Database Layer:** SQLAlchemy models and database operations.
- **Migration Layer:** Alembic database migrations.
- **Database:** PostgreSQL.

## Postman

The Postman collection is available in:

`postman/Task_Manager_API.postman_collection.json`

It can be imported into Postman to interact with the API endpoints.

## Unit Tests

Unit tests are available in the `tests/` directory.

Run the tests using:

```bash
uv run pytest -v
```

## Project Documentation

Detailed technical documentation is available in the `docs/` directory, including:

- REST API Design
- GraphQL Design
- gRPC Design
- Database Design
- JWT Design
- API Versioning
- Database Indexing Strategy
- ERD

## Docker

The application uses Docker Compose to run the PostgreSQL database locally.

```bash
docker compose -f docker/compose.yaml up -d
```

To stop the containers:

```bash
docker compose -f docker/compose.yaml down
```
