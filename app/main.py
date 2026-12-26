
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from fastapi import FastAPI, Depends, HTTPException, Query
from typing import Literal

import logging
import time

from fastapi import Request
from fastapi.responses import JSONResponse

from app.database import engine, Base, SessionLocal
from app import models, schemas
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog Management API")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# JWT Authentication
security = HTTPBearer()


# Get logged-in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    user_id = verify_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    current_user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return current_user

# -------------------------
# CURRENT USER PROFILE
# -------------------------

@app.get("/users/me", response_model=schemas.UserResponse)
def get_my_profile(
    current_user: models.User = Depends(get_current_user)
):
    return current_user

# Home route
@app.get("/")
def home():
    return {"message": "Welcome to Blog Management API"}


# -------------------------
# USER REGISTRATION
# -------------------------

@app.post("/users/register", response_model=schemas.UserResponse)
def register_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        (models.User.email == user.email) |
        (models.User.username == user.username)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# -------------------------
# USER LOGIN
# -------------------------

@app.post("/users/login", response_model=schemas.TokenResponse)
def login_user(
    user: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password_correct = verify_password(
        user.password,
        existing_user.password
    )

    if not password_correct:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": str(existing_user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# -------------------------
# CURRENT USER PROFILE
# -------------------------



@app.get("/blogs")
def get_blogs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=11, ge=1, le=100),
    search: str | None = None,
    sort: Literal["newest", "oldest", "title"] = "newest",
    db: Session = Depends(get_db)
):
    query = db.query(models.Blog)

    # Search
    if search:
        query = query.filter(
            models.Blog.title.ilike(f"%{search.strip()}%")
        )

    # Total records
    total = query.count()

    # Sorting
    if sort == "newest":
        query = query.order_by(models.Blog.id.desc())

    elif sort == "oldest":
        query = query.order_by(models.Blog.id.asc())

    elif sort == "title":
        query = query.order_by(models.Blog.title.asc())

    # Pagination
    blogs = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "blogs": blogs
    }






# -------------------------
# CREATE BLOG
# -------------------------

@app.post("/blogs", response_model=schemas.BlogResponse)
def create_blog(
    blog: schemas.BlogCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_blog = models.Blog(
        title=blog.title,
        content=blog.content,
        owner_id=current_user.id
    )

    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return new_blog



# -------------------------
# GET SINGLE BLOG
# -------------------------

@app.get("/blogs/{blog_id}", response_model=schemas.BlogResponse)
def get_blog(
    blog_id: int,
    db: Session = Depends(get_db)
):
    blog = db.query(models.Blog).filter(
        models.Blog.id == blog_id
    ).first()

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    return blog


# -------------------------
# UPDATE BLOG
# -------------------------

@app.put("/blogs/{blog_id}", response_model=schemas.BlogResponse)
def update_blog(
    blog_id: int,
    updated_blog: schemas.BlogCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    blog = db.query(models.Blog).filter(
        models.Blog.id == blog_id
    ).first()

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    if blog.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this blog"
        )

    blog.title = updated_blog.title
    blog.content = updated_blog.content

    db.commit()
    db.refresh(blog)

    return blog


# -------------------------
# DELETE BLOG
# -------------------------

@app.delete("/blogs/{blog_id}")
def delete_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    blog = db.query(models.Blog).filter(
        models.Blog.id == blog_id
    ).first()

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    if blog.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this blog"
        )

    db.delete(blog)
    db.commit()

    return {"message": "Blog deleted successfully"}


#GOLOBAL EXCEPTIONAL HANDLER
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.exception(
        f"Unexpected error: {request.method} {request.url.path}"
    )

    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal Server Error",
            "detail": "Something went wrong. Please try again later."
        }
    )
    # REQUEST LOGGING MIDDLEWARE
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time

    logger.info(
        f"{request.method} {request.url.path} "
        f"Status: {response.status_code} "
        f"Time: {process_time:.4f}s"
    )

    return response