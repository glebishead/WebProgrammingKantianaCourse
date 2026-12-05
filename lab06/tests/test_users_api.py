"""
Integration-тесты для API endpoints.
Тестируют полный путь: HTTP -> Handler -> Service -> Repository -> БД.
"""
import pytest


class TestGetUsers:
    def test_get_empty_list(self, client):
        response = client.get("/users/")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_users_after_creation(self, client):
        # Создаём пользователя
        client.post("/users/", json={
            "name": "Иван", "email": "ivan@example.com", "age": 25
        })
        response = client.get("/users/")
        assert response.status_code == 200
        assert len(response.json()) == 1


class TestCreateUser:
    def test_create_user_success(self, client):
        response = client.post("/users/", json={
            "name": "Мария", "email": "maria@example.com", "age": 30
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Мария"
        assert data["email"] == "maria@example.com"
        assert "id" in data
        assert "created_at" in data

    def test_create_user_duplicate_email(self, client):
        client.post("/users/", json={
            "name": "Иван", "email": "dup@example.com", "age": 25
        })
        response = client.post("/users/", json={
            "name": "Другой", "email": "dup@example.com", "age": 30
        })
        assert response.status_code == 400
        assert "уже существует" in response.json()["detail"]


class TestGetUserById:
    def test_get_existing_user(self, client):
        create_resp = client.post("/users/", json={
            "name": "Иван", "email": "ivan@example.com", "age": 25
        })
        user_id = create_resp.json()["id"]

        response = client.get(f"/users/{user_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Иван"

    def test_get_nonexistent_user(self, client):
        response = client.get("/users/999")
        assert response.status_code == 404


class TestUpdateUser:
    def test_update_user_success(self, client):
        create_resp = client.post("/users/", json={
            "name": "Иван", "email": "ivan@example.com", "age": 25
        })
        user_id = create_resp.json()["id"]

        response = client.put(f"/users/{user_id}", json={"age": 26})
        assert response.status_code == 200
        assert response.json()["age"] == 26

    def test_update_nonexistent_user(self, client):
        response = client.put("/users/999", json={"age": 26})
        assert response.status_code == 404


class TestDeleteUser:
    def test_delete_user_success(self, client):
        create_resp = client.post("/users/", json={
            "name": "Иван", "email": "ivan@example.com", "age": 25
        })
        user_id = create_resp.json()["id"]

        response = client.delete(f"/users/{user_id}")
        assert response.status_code == 204

        # Проверяем, что пользователь действительно удалён
        get_response = client.get(f"/users/{user_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_user(self, client):
        response = client.delete("/users/999")
        assert response.status_code == 404