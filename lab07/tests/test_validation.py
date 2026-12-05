"""
Тесты валидации входных данных (Pydantic).
Проверяют граничные и ошибочные сценарии.
"""
import pytest


class TestValidation:
    """Граничные случаи валидации полей."""

    def test_name_too_short(self, client):
        response = client.post("/users/", json={
            "name": "A",  # min_length=2
            "email": "a@example.com",
            "age": 25
        })
        assert response.status_code == 422

    def test_name_too_long(self, client):
        response = client.post("/users/", json={
            "name": "A" * 51,  # max_length=50
            "email": "a@example.com",
            "age": 25
        })
        assert response.status_code == 422

    def test_invalid_email_format(self, client):
        response = client.post("/users/", json={
            "name": "Иван",
            "email": "not-an-email",
            "age": 25
        })
        assert response.status_code == 422

    def test_age_too_young(self, client):
        response = client.post("/users/", json={
            "name": "Иван",
            "email": "ivan@example.com",
            "age": 17  # ge=18
        })
        assert response.status_code == 422

    def test_age_too_old(self, client):
        response = client.post("/users/", json={
            "name": "Иван",
            "email": "ivan@example.com",
            "age": 121  # le=120
        })
        assert response.status_code == 422

    def test_missing_required_fields(self, client):
        # Отсутствует email (обязательное поле)
        response = client.post("/users/", json={
            "name": "Иван",
            "age": 25
        })
        assert response.status_code == 422

    def test_invalid_json_body(self, client):
        response = client.post(
            "/users/",
            content="not a json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_age_is_optional(self, client):
        # age не указан — должно сработать
        response = client.post("/users/", json={
            "name": "Иван",
            "email": "ivan@example.com"
        })
        assert response.status_code == 201
        assert response.json()["age"] is None