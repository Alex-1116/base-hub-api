import pytest


def test_create_article_unauthorized(client):
    """
    验证未登录状态下能否正确拦截 POST 请求。
    """
    response = client.post(
        "/api/v1/articles/",
        json={"title": "Test Article", "content": "This is a test article."}
    )
    assert response.status_code == 401
    assert response.json()["code"] == 401


def test_create_article_success(client):
    """
    验证用户能否成功创建文章，以及数据库关联是否正确。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "article_author@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "article_author@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建文章
    response = client.post(
        "/api/v1/articles/",
        json={"title": "My First Article", "content": "This is the content of my first article."},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My First Article"
    assert data["content"] == "This is the content of my first article."
    assert data["author_id"] == 1
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data
    assert "author" in data
    assert data["author"]["email"] == "article_author@test.com"


def test_list_articles(client):
    """
    验证分页获取文章列表（免登录）。
    """
    response = client.get("/api/v1/articles/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_list_articles_pagination(client):
    """
    验证分页参数。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "pagination@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "pagination@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建多篇文章
    for i in range(5):
        client.post(
            "/api/v1/articles/",
            json={"title": f"Article {i}", "content": f"Content {i}"},
            headers={"Authorization": f"Bearer {token}"}
        )

    # 测试分页
    response = client.get("/api/v1/articles/?skip=0&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

    response = client.get("/api/v1/articles/?skip=2&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_article_detail(client):
    """
    验证根据 ID 获取文章详情。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "detail@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "detail@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建文章
    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Detail Test", "content": "Content for detail test."},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    # 获取文章详情（免登录）
    response = client.get(f"/api/v1/articles/{article_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Detail Test"
    assert data["content"] == "Content for detail test."
    assert data["author"]["email"] == "detail@test.com"


def test_get_article_not_found(client):
    """
    验证获取不存在的文章返回 404。
    """
    response = client.get("/api/v1/articles/99999")
    assert response.status_code == 404


def test_update_article_success(client):
    """
    验证成功修改自己的文章。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "update_owner@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "update_owner@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建文章
    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Original Title", "content": "Original content."},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    # 更新文章
    response = client.put(
        f"/api/v1/articles/{article_id}",
        json={"title": "Updated Title", "content": "Updated content."},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["content"] == "Updated content."


def test_update_article_partial(client):
    """
    验证部分更新文章（只更新 title）。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "partial_update@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "partial_update@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建文章
    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Original Title", "content": "Original content."},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    # 只更新 title
    response = client.put(
        f"/api/v1/articles/{article_id}",
        json={"title": "Only Title Updated"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Only Title Updated"
    assert data["content"] == "Original content."


def test_update_article_unauthorized(client):
    """
    验证越权修改他人文章时的错误提示是否符合预期（返回 403 Forbidden）。
    """
    # 注册第一个用户并创建文章
    client.post(
        "/api/v1/auth/register",
        json={"email": "owner@test.com", "password": "password123"}
    )
    owner_login = client.post(
        "/api/v1/auth/login",
        data={"username": "owner@test.com", "password": "password123"}
    )
    owner_token = owner_login.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Owner's Article", "content": "This belongs to owner."},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    article_id = create_response.json()["id"]

    # 注册第二个用户（攻击者）
    client.post(
        "/api/v1/auth/register",
        json={"email": "attacker@test.com", "password": "password123"}
    )
    attacker_login = client.post(
        "/api/v1/auth/login",
        data={"username": "attacker@test.com", "password": "password123"}
    )
    attacker_token = attacker_login.json()["access_token"]

    # 攻击者尝试修改他人的文章
    response = client.put(
        f"/api/v1/articles/{article_id}",
        json={"title": "Hacked Title"},
        headers={"Authorization": f"Bearer {attacker_token}"}
    )
    assert response.status_code == 403
    assert response.json()["code"] == 403


def test_delete_article_success(client):
    """
    验证成功删除自己的文章。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "delete_owner@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "delete_owner@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # 创建文章
    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "To Be Deleted", "content": "This will be deleted."},
        headers={"Authorization": f"Bearer {token}"}
    )
    article_id = create_response.json()["id"]

    # 删除文章
    response = client.delete(
        f"/api/v1/articles/{article_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200

    # 验证文章已被删除
    get_response = client.get(f"/api/v1/articles/{article_id}")
    assert get_response.status_code == 404


def test_delete_article_unauthorized(client):
    """
    验证越权删除他人文章时的错误提示是否符合预期（返回 403 Forbidden）。
    """
    # 注册第一个用户并创建文章
    client.post(
        "/api/v1/auth/register",
        json={"email": "owner2@test.com", "password": "password123"}
    )
    owner_login = client.post(
        "/api/v1/auth/login",
        data={"username": "owner2@test.com", "password": "password123"}
    )
    owner_token = owner_login.json()["access_token"]

    create_response = client.post(
        "/api/v1/articles/",
        json={"title": "Owner's Article 2", "content": "This belongs to owner 2."},
        headers={"Authorization": f"Bearer {owner_token}"}
    )
    article_id = create_response.json()["id"]

    # 注册第二个用户（攻击者）
    client.post(
        "/api/v1/auth/register",
        json={"email": "attacker2@test.com", "password": "password123"}
    )
    attacker_login = client.post(
        "/api/v1/auth/login",
        data={"username": "attacker2@test.com", "password": "password123"}
    )
    attacker_token = attacker_login.json()["access_token"]

    # 攻击者尝试删除他人的文章
    response = client.delete(
        f"/api/v1/articles/{article_id}",
        headers={"Authorization": f"Bearer {attacker_token}"}
    )
    assert response.status_code == 403
    assert response.json()["code"] == 403

    # 验证文章仍然存在
    get_response = client.get(f"/api/v1/articles/{article_id}")
    assert get_response.status_code == 200


def test_delete_article_not_found(client):
    """
    验证删除不存在的文章返回 404。
    """
    # 注册并登录用户
    client.post(
        "/api/v1/auth/register",
        json={"email": "delete_notfound@test.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "delete_notfound@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    response = client.delete(
        "/api/v1/articles/99999",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404
