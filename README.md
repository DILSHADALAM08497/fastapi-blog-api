# FastAPI Blog API

A RESTful Blog Management API built using **FastAPI, PostgreSQL, SQLAlchemy, and JWT Authentication**. This project provides secure user authentication and blog management operations with ownership-based authorization, pagination, search, and automated API testing.

## Features

- User Registration and Login
- Secure Password Hashing using Argon2
- JWT-based Authentication
- Protected API Endpoints
- Create, Read, Update, and Delete (CRUD) Blogs
- User-based Blog Ownership
- Pagination and Search
- Sorting Blogs
- Input Validation using Pydantic
- PostgreSQL Database Integration
- Automated API Testing using Pytest

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| FastAPI | REST API Development |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Pydantic | Data Validation |
| JWT | Authentication |
| Argon2 | Password Hashing |
| Pytest | Automated Testing |

## Project Structure

```text
Backend Project/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── db_check.py
│
├── tests/
│   ├── __init__.py
│   └── test_api.py
│
├── .gitignore
├── README.md
└── .env
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/DILSHADALAM08497/fastapi-blog-api.git
```

### 2. Navigate to the Project Directory

```bash
cd fastapi-blog-api
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] pwdlib[argon2] email-validator pytest httpx
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Configure your database URL and JWT settings according to your local environment.

Example variable names:

```env
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Important:** Never commit your actual `.env` file or secret keys to GitHub.

### 6. Run the Application

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users/register` | Register a new user |
| POST | `/users/login` | Login and generate JWT |
| GET | `/users/me` | Get authenticated user profile |
| POST | `/blogs` | Create a blog |
| GET | `/blogs` | Get blogs with pagination and search |
| GET | `/blogs/{blog_id}` | Get a specific blog |
| PUT | `/blogs/{blog_id}` | Update an existing blog |
| DELETE | `/blogs/{blog_id}` | Delete a blog |

## Automated Testing

This project includes automated API tests using Pytest and a separate SQLite test database.

Run tests using:

```bash
python -m pytest -v
```

**Latest test result:** 22 tests passed.

## Authentication and Authorization

- Passwords are securely hashed using Argon2.
- JWT tokens are generated after successful login.
- Protected endpoints require a valid Bearer token.
- Users can update or delete only their own blogs.

## Future Improvements

- Alembic Database Migrations
- React Frontend Integration
- Cloud Deployment
- Advanced API Monitoring

## Author

**Dilshad Alam**

GitHub: https://github.com/DILSHADALAM08497

---

If you find this project useful, feel free to explore the repository and its source code.