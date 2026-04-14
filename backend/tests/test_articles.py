import pytest
from app.models.article import Article

def test_create_article_unauthorized(client):
    response = client.post(
        "/api/v1/articles/",
        json={"title": "Test Article", "content": "Test Content"}
    )
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Not authenticated"}

def test_create_article_success(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "author@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    response = client.post(
        "/api/v1/articles/",
        json={"title": "Test Article", "content": "Test Content"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Article"
    assert data["content"] == "Test Content"
    assert "id" in data
    assert data["author"]["email"] == "author@test.com"

def test_list_articles(client):
    response = client.get("/api/v1/articles/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_list_articles_pagination(client):
    response = client.get("/api/v1/articles/?skip=0&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 5

def test_get_article_by_id(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Article for Get Test", "content": "Content for Get Test"},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    response = client.get(f"/api/v1/articles/{article_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Article for Get Test"
    assert data["content"] == "Content for Get Test"

def test_get_article_not_found(client):
    response = client.get("/api/v1/articles/99999")
    assert response.status_code == 404
    assert response.json() == {"code": 404, "message": "Article not found"}

def test_update_article_success(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Article to Update", "content": "Original Content"},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/articles/{article_id}",
        json={"title": "Updated Title", "content": "Updated Content"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["content"] == "Updated Content"

def test_update_article_unauthorized(client):
    response = client.put(
        "/api/v1/articles/1",
        json={"title": "Updated Title", "content": "Updated Content"}
    )
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Not authenticated"}

def test_update_article_forbidden(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "other_user@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    author_token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Author's Article", "content": "Author's Content"},
        headers={"Authorization": f"Bearer {author_token}"}
    )
    article_id = create_response.json()["id"]

    other_login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "other_user@test.com", "password": "password123"}
    )
    other_token = other_login_response.json()["access_token"]

    response = client.put(
        f"/api/v1/articles/{article_id}",
        json={"title": "Hacked Title", "content": "Hacked Content"},
        headers={"Authorization": f"Bearer {other_token}"}
    )
    assert response.status_code == 403
    assert response.json() == {"code": 403, "message": "You can only update your own articles"}

def test_delete_article_success(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Article to Delete", "content": "Content to Delete"},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/articles/{article_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json() == {"message": "Article deleted successfully"}

    get_response = client.get(f"/api/v1/articles/{article_id}")
    assert get_response.status_code == 404

def test_delete_article_forbidden(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    author_token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Protected Article", "content": "Protected Content"},
        headers={"Authorization": f"Bearer {author_token}"}
    )
    article_id = create_response.json()["id"]

    other_login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "other_user@test.com", "password": "password123"}
    )
    other_token = other_login_response.json()["access_token"]

    response = client.delete(
        f"/api/v1/articles/{article_id}",
        headers={"Authorization": f"Bearer {other_token}"}
    )
    assert response.status_code == 403
    assert response.json() == {"code": 403, "message": "You can only delete your own articles"}

def test_delete_article_not_found(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    response = client.delete(
        "/api/v1/articles/99999",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404
    assert response.json() == {"code": 404, "message": "Article not found"}
