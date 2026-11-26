from sqlalchemy import text,select
from fastapi import FastAPI, Depends,HTTPException,Response,status, Request
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.routers.health import router as health_router

from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse, RefreshTokenRequest
from app.services.user_service import create_user, authenticate_user,get_or_create_google_user
from app.core.dependencies import get_current_user,require_role
from app.models.user import User

from app.schemas.task import TaskCreate, TaskResponse,TaskUpdate, TaskPatch
from app.services.task_service import create_task, get_tasks,get_task_by_id, update_task, patch_task,delete_task,search_tasks

from app.schemas.comment import CommentCreate, CommentResponse
from app.services.comment_service import create_comment,get_comments, get_comment_by_id,delete_comment

from app.schemas.job import JobResponse
from app.services.job_service import create_export_job, get_job_by_id
from uuid import UUID

from app.core.security import create_access_token, create_refresh_token,verify_refresh_token
from jose import JWTError

from starlette.middleware.sessions import SessionMiddleware
from app.core.config import settings

from app.services.google_oauth_service import oauth

app = FastAPI(
    title="Task Manager API",
    description="Backend API for managing tasks, users, and authentication.",
    version="1.0.0",
)


app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET,
)

#Register the router
app.include_router(health_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Welcome to Task Manager API"}

@app.get("/test-db")
def test_database(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))

    return {
        "message": "Database connection successful",
        "result": result.scalar()
    }


@app.get("/api/v1/users/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


#user registration endpoint
@app.post("/api/v1/auth/register", response_model=UserResponse, status_code=201)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    new_user = create_user(db, user_data)
    return new_user


@app.post("/api/v1/auth/login", response_model=TokenResponse)
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db),
):
    user = authenticate_user(db, login_data)

    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )

    refresh_token = create_refresh_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@app.post("/api/v1/auth/refresh", response_model=TokenResponse)
def refresh_access_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        payload = verify_refresh_token(token_data.refresh_token)
        user_id = int(payload["sub"])

    except (JWTError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    new_access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )

    return {
        "access_token": new_access_token,
        "refresh_token": token_data.refresh_token,
        "token_type": "bearer",
    }


@app.get("/api/v1/users", response_model=list[UserResponse])
def get_all_users(
    current_user: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
#tells SQLAlchemy to fetch all records from the users table in PostgreSQL.
    users = db.query(User).all()#I want to query the users table from the database,ie SELECT * FROM users;
    return users

@app.get("/api/v1/users/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: int,
    current_user: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
#
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user


    #task api endpoints
@app.post("/api/v1/tasks", response_model=TaskResponse, status_code=201)
def create_task_endpoint(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_task(db, task_data, current_user)   #	Calls the service to save the task

#pagginated get api
@app.get("/api/v1/tasks", response_model=list[TaskResponse])
def get_tasks_endpoint(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_tasks(db, current_user, skip, limit)#Calls the service to retrieve the user's tasks.


@app.get("/api/v1/tasks/search", response_model=list[TaskResponse])
def search_tasks_endpoint(
    search_term: str,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return search_tasks(db, current_user, search_term, skip, limit)

@app.get("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def get_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task_by_id(db, task_id, current_user)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@app.put("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def update_task_endpoint(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = update_task(db, task_id, task_data, current_user)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task

@app.patch("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def patch_task_endpoint(
    task_id: int,
    task_data: TaskPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = patch_task(db, task_id, task_data, current_user)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task

@app.delete("/api/v1/tasks/{task_id}", status_code=204)
def delete_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = delete_task(db, task_id, current_user)

    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return Response(status_code=204)


#comment endpoints

@app.post("/api/v1/tasks/{task_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment_endpoint(
    task_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comment = create_comment(db, task_id, comment_data, current_user)

    if comment is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return comment

@app.get("/api/v1/tasks/{task_id}/comments", response_model=list[CommentResponse])
def get_comments_endpoint(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comments = get_comments(db, task_id, current_user)

    if comments is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return comments

@app.get("/api/v1/tasks/{task_id}/comments/{comment_id}",response_model=CommentResponse)
def get_comment_endpoint(
    task_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comment = get_comment_by_id(db, task_id, comment_id, current_user)

    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")

    return comment

@app.delete(
    "/api/v1/tasks/{task_id}/comments/{comment_id}",
    status_code=204
)
def delete_comment_endpoint(
    task_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = delete_comment(db, task_id, comment_id, current_user)

    if result is None:
        raise HTTPException(status_code=404, detail="Comment not found")

    return Response(status_code=204)

#job endpoints
@app.post( "/api/v1/tasks/export",response_model=JobResponse,status_code=202)
def create_export_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = create_export_job(db, current_user)
    return job

@app.get("/api/v1/jobs/{job_id}",response_model=JobResponse)
def get_job_status_endpoint(
    job_id: UUID,#Our Job model uses a UUID primary key
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = get_job_by_id(db, job_id, current_user)

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job

@app.get("/api/v1/auth/google/login")
async def google_login(request: Request):
    redirect_uri = request.url_for("google_callback")
    return await oauth.google.authorize_redirect(request, redirect_uri)

@app.get("/api/v1/auth/google/callback", response_model=TokenResponse)
async def google_callback(
    request: Request,
    db: Session = Depends(get_db),
):
    token = await oauth.google.authorize_access_token(request)

    user_info = token.get("userinfo")

    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not retrieve Google user information",
        )

    google_id = user_info.get("sub")
    email = user_info.get("email")
    name = user_info.get("name")
    email_verified = user_info.get("email_verified")

    if not google_id or not email or not name or not email_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or unverified Google account",
        )

    user = get_or_create_google_user(
        db=db,
        google_id=google_id,
        email=email,
        name=name,
    )

    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )

    refresh_token = create_refresh_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }