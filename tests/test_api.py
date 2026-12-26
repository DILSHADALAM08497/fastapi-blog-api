
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from fastapi.testclient import TestClient

from app.main import app, get_db
from app.database import Base


def create_test_user(username, email):
    client.post(
        "/users/register",
        json={
            "username": username,
            "email": email,
            "password": "password123"
        }
    )

    login_response = client.post(
        "/users/login",
        json={
            "email": email,
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }



def test_user_registration():
    response = client.post(
        "/users/register",
        json={
            "username": "testuser",
            "email": "testuser@gmail.com",
            "password": "password123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "testuser"
    assert data["email"] == "testuser@gmail.com"
    assert "password" not in data


def test_duplicate_email_registration():
    user_data = {
        "username": "userone",
        "email": "same@gmail.com",
        "password": "password123"
    }

    # First registration
    response1 = client.post(
        "/users/register",
        json=user_data
    )

    assert response1.status_code == 200

    # Second registration with same email
    response2 = client.post(
        "/users/register",
        json={
            "username": "usertwo",
            "email": "same@gmail.com",
            "password": "password123"
        }
    )

    assert response2.status_code == 400


def test_duplicate_username_registration():
    user_data = {
        "username": "sameuser",
        "email": "first@gmail.com",
        "password": "password123"
    }

    # First registration
    response1 = client.post(
        "/users/register",
        json=user_data
    )

    assert response1.status_code == 200

    # Second registration with same username
    response2 = client.post(
        "/users/register",
        json={
            "username": "sameuser",
            "email": "second@gmail.com",
            "password": "password123"
        }
    )

    assert response2.status_code == 400



# Separate Test Database
TEST_DATABASE_URL = "sqlite:///./test.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Test database connection
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Replace original database dependency
app.dependency_overrides[get_db] = override_get_db


client = TestClient(app)


# Reset test database before every test
@pytest.fixture(autouse=True)
def reset_test_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Blog Management API"
    }


def test_get_blogs():
    response = client.get("/blogs")

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert "blogs" in data


def test_user_profile_without_token():
    response = client.get("/users/me")

    assert response.status_code == 401

def test_user_login():
    # First register a user
    client.post(
        "/users/register",
        json={
            "username": "loginuser",
            "email": "login@gmail.com",
            "password": "password123"
        }
    )

    # Login with correct credentials
    response = client.post(
        "/users/login",
        json={
            "email": "login@gmail.com",
            "password": "password123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 0


def test_login_wrong_password():
    # Register user
    client.post(
        "/users/register",
        json={
            "username": "wrongpassuser",
            "email": "wrongpass@gmail.com",
            "password": "password123"
        }
    )

    # Login with wrong password
    response = client.post(
        "/users/login",
        json={
            "email": "wrongpass@gmail.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unregistered_email():
    response = client.post(
        "/users/login",
        json={
            "email": "unknown@gmail.com",
            "password": "password123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    

def test_user_profile_with_valid_token():
    # Register user
    client.post(
        "/users/register",
        json={
            "username": "jwtuser",
            "email": "jwt@gmail.com",
            "password": "password123"
        }
    )

    # Login user
    login_response = client.post(
        "/users/login",
        json={
            "email": "jwt@gmail.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    # Access protected profile API
    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["username"] == "jwtuser"
    assert response.json()["email"] == "jwt@gmail.com"


def test_user_profile_with_invalid_token():
    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid_token_123"
        }
    )

    assert response.status_code == 401


def test_create_blog():
    # Register user
    client.post(
        "/users/register",
        json={
            "username": "bloguser",
            "email": "bloguser@gmail.com",
            "password": "password123"
        }
    )

    # Login user
    login_response = client.post(
        "/users/login",
        json={
            "email": "bloguser@gmail.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    # Create blog
    response = client.post(
        "/blogs",
        json={
            "title": "My First Blog",
            "content": "This is my first automated test blog."
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "My First Blog"
    assert response.json()["content"] == "This is my first automated test blog."


def test_create_blog_without_token():
    response = client.post(
        "/blogs",
        json={
            "title": "Unauthorized Blog",
            "content": "This should not be created."
        }
    )

    assert response.status_code == 401


def test_get_all_blogs():
    # Register user
    client.post(
        "/users/register",
        json={
            "username": "listuser",
            "email": "listuser@gmail.com",
            "password": "password123"
        }
    )

    # Login user
    login_response = client.post(
        "/users/login",
        json={
            "email": "listuser@gmail.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    # Create a blog
    client.post(
        "/blogs",
        json={
            "title": "Python",
            "content": "Learning Python"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    # Get all blogs
    response = client.get("/blogs")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["blogs"]) == 1
    assert data["blogs"][0]["title"] == "Python"


def test_get_single_blog():
    # Register user
    client.post(
        "/users/register",
        json={
            "username": "singleuser",
            "email": "singleuser@gmail.com",
            "password": "password123"
        }
    )

    # Login user
    login_response = client.post(
        "/users/login",
        json={
            "email": "singleuser@gmail.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    # Create blog
    create_response = client.post(
        "/blogs",
        json={
            "title": "FastAPI Testing",
            "content": "Testing individual blog."
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    blog_id = create_response.json()["id"]

    # Get single blog
    response = client.get(f"/blogs/{blog_id}")

    assert response.status_code == 200
    assert response.json()["id"] == blog_id
    assert response.json()["title"] == "FastAPI Testing"


def test_get_nonexistent_blog():
    response = client.get("/blogs/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Blog not found"

#update blog

def test_update_blog():
    headers = create_test_user(
        "updateuser",
        "update@gmail.com"
    )

    create_response = client.post(
        "/blogs",
        json={
            "title": "Old Title",
            "content": "Old Content"
        },
        headers=headers
    )

    blog_id = create_response.json()["id"]

    response = client.put(
        f"/blogs/{blog_id}",
        json={
            "title": "Updated Title",
            "content": "Updated Content"
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["content"] == "Updated Content"


def test_update_other_users_blog():
    user_a_headers = create_test_user(
        "owneruser",
        "owner@gmail.com"
    )

    user_b_headers = create_test_user(
        "otheruser",
        "other@gmail.com"
    )

    # User A creates blog
    create_response = client.post(
        "/blogs",
        json={
            "title": "Owner Blog",
            "content": "This belongs to User A"
        },
        headers=user_a_headers
    )

    blog_id = create_response.json()["id"]

    # User B tries to update User A's blog
    response = client.put(
        f"/blogs/{blog_id}",
        json={
            "title": "Hacked Title",
            "content": "Unauthorized update"
        },
        headers=user_b_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You are not allowed to update this blog"


def test_update_nonexistent_blog():
    headers = create_test_user(
        "missinguser",
        "missing@gmail.com"
    )

    response = client.put(
        "/blogs/9999",
        json={
            "title": "New Title",
            "content": "New Content"
        },
        headers=headers
    )

    assert response.status_code == 404

#DELETE Blog


def test_delete_blog():
    headers = create_test_user(
        "deleteuser",
        "delete@gmail.com"
    )

    create_response = client.post(
        "/blogs",
        json={
            "title": "Delete Me",
            "content": "This blog will be deleted"
        },
        headers=headers
    )

    blog_id = create_response.json()["id"]

    response = client.delete(
        f"/blogs/{blog_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Blog deleted successfully"

    # Verify blog no longer exists
    get_response = client.get(f"/blogs/{blog_id}")

    assert get_response.status_code == 404


def test_delete_other_users_blog():
    user_a_headers = create_test_user(
        "deleteowner",
        "deleteowner@gmail.com"
    )

    user_b_headers = create_test_user(
        "deleteother",
        "deleteother@gmail.com"
    )

    # User A creates blog
    create_response = client.post(
        "/blogs",
        json={
            "title": "Protected Blog",
            "content": "Only User A can delete this"
        },
        headers=user_a_headers
    )

    blog_id = create_response.json()["id"]

    # User B tries to delete it
    response = client.delete(
        f"/blogs/{blog_id}",
        headers=user_b_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You are not allowed to delete this blog"

    # Verify blog still exists
    get_response = client.get(f"/blogs/{blog_id}")

    assert get_response.status_code == 200


def test_delete_nonexistent_blog():
    headers = create_test_user(
        "deleteunknown",
        "deleteunknown@gmail.com"
    )

    response = client.delete(
        "/blogs/9999",
        headers=headers
    )

    assert response.status_code == 404

