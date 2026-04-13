import pytest
from fastapi.testclient import TestClient

class TestArticles:
    def test_unauthenticated_cannot_create_article(self, client: TestClient):
        response = client.post(
            "/api/v1/articles/",
            json={"title": "Test Article", "content": "Test content"}
        )
        assert response.status_code == 401

    def test_create_article_success(self, client: TestClient):
        client.post(
            "/api/v1/auth/register",
            json={"email": "author@test.com", "password": "password123"}
        )
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        token = login_response.json()["access_token"]

        response = client.post(
            "/api/v1/articles/",
            json={"title": "My First Article", "content": "Hello World"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "My First Article"
        assert data["content"] == "Hello World"
        assert data["author"]["email"] == "author@test.com"
        assert data["author_id"] == data["author"]["id"]

    def test_get_articles_list(self, client: TestClient):
        response = client.get("/api/v1/articles/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_article_detail(self, client: TestClient):
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        token = login_response.json()["access_token"]

        create_response = client.post(
            "/api/v1/articles/",
            json={"title": "Detail Test", "content": "Detail content"},
            headers={"Authorization": f"Bearer {token}"}
        )
        article_id = create_response.json()["id"]

        response = client.get(f"/api/v1/articles/{article_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Detail Test"
        assert data["content"] == "Detail content"

    def test_update_own_article_success(self, client: TestClient):
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        token = login_response.json()["access_token"]

        create_response = client.post(
            "/api/v1/articles/",
            json={"title": "Update Test", "content": "Original content"},
            headers={"Authorization": f"Bearer {token}"}
        )
        article_id = create_response.json()["id"]

        response = client.put(
            f"/api/v1/articles/{article_id}",
            json={"title": "Updated Title", "content": "Updated content"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["content"] == "Updated content"

    def test_cannot_update_other_user_article(self, client: TestClient):
        client.post(
            "/api/v1/auth/register",
            json={"email": "attacker@test.com", "password": "password123"}
        )
        attacker_login = client.post(
            "/api/v1/auth/login",
            data={"username": "attacker@test.com", "password": "password123"}
        )
        attacker_token = attacker_login.json()["access_token"]

        author_login = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        author_token = author_login.json()["access_token"]

        create_response = client.post(
            "/api/v1/articles/",
            json={"title": "Victim Article", "content": "Victim content"},
            headers={"Authorization": f"Bearer {author_token}"}
        )
        article_id = create_response.json()["id"]

        response = client.put(
            f"/api/v1/articles/{article_id}",
            json={"title": "Hacked Title"},
            headers={"Authorization": f"Bearer {attacker_token}"}
        )
        assert response.status_code == 403
        assert "Not authorized" in response.json()["message"]

    def test_delete_own_article_success(self, client: TestClient):
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        token = login_response.json()["access_token"]

        create_response = client.post(
            "/api/v1/articles/",
            json={"title": "Delete Test", "content": "Delete me"},
            headers={"Authorization": f"Bearer {token}"}
        )
        article_id = create_response.json()["id"]

        response = client.delete(
            f"/api/v1/articles/{article_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 204

        get_response = client.get(f"/api/v1/articles/{article_id}")
        assert get_response.status_code == 404

    def test_cannot_delete_other_user_article(self, client: TestClient):
        attacker_login = client.post(
            "/api/v1/auth/login",
            data={"username": "attacker@test.com", "password": "password123"}
        )
        attacker_token = attacker_login.json()["access_token"]

        author_login = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        author_token = author_login.json()["access_token"]

        create_response = client.post(
            "/api/v1/articles/",
            json={"title": "Delete Victim", "content": "Don't delete me"},
            headers={"Authorization": f"Bearer {author_token}"}
        )
        article_id = create_response.json()["id"]

        response = client.delete(
            f"/api/v1/articles/{article_id}",
            headers={"Authorization": f"Bearer {attacker_token}"}
        )
        assert response.status_code == 403
        assert "Not authorized" in response.json()["message"]

    def test_articles_pagination(self, client: TestClient):
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "author@test.com", "password": "password123"}
        )
        token = login_response.json()["access_token"]

        for i in range(15):
            client.post(
                "/api/v1/articles/",
                json={"title": f"Article {i}", "content": f"Content {i}"},
                headers={"Authorization": f"Bearer {token}"}
            )

        response = client.get("/api/v1/articles/?skip=0&limit=5")
        assert len(response.json()) == 5

        response = client.get("/api/v1/articles/?skip=5&limit=5")
        assert len(response.json()) == 5