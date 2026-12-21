"""Регрессионные тесты для backend.

Адаптация юнит-тестов из лабораторной работы №4 (там приложение
user_server с in-memory fake_db и поиском по email) под приложение
user_backend из лабораторной работы №6: FastAPI + SQLAlchemy + PostgreSQL,
где ресурс адресуется по id.

Тесты не требуют живой PostgreSQL: фикстура client из conftest.py
подменяет движок на SQLite в памяти.
"""

from .conftest import USERS


def test_get_existed_user(client):
    """Получение существующего пользователя"""
    response = client.get(f"/api/v1/users/{USERS[0]['id']}")

    assert response.status_code == 200
    assert response.json() == USERS[0]


def test_get_unexisted_user(client):
    """Получение несуществующего пользователя"""
    response = client.get("/api/v1/users/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_get_users_list(client):
    """Получение списка пользователей"""
    response = client.get("/api/v1/users/")

    assert response.status_code == 200
    # порядок строк БД не гарантирован, поэтому сравниваем как множества
    by_id = {user["id"]: user for user in response.json()}
    assert by_id == {user["id"]: user for user in USERS}


def test_create_user(client):
    """Создание пользователя с валидными данными"""
    payload = {"name": "Sergey Sergeev", "age": 40, "male": False}

    response = client.post("/api/v1/users/", json=payload)

    assert response.status_code == 201
    new_id = response.json()
    assert new_id not in {user["id"] for user in USERS}

    stored = client.get(f"/api/v1/users/{new_id}")
    assert stored.status_code == 200
    assert stored.json() == {"id": new_id, **payload}


def test_create_user_with_invalid_data(client):
    """Создание пользователя с невалидными данными (без имени)"""
    response = client.post("/api/v1/users/", json={"age": 40})

    assert response.status_code == 422


def test_update_user_name(client):
    """Изменение имени пользователя"""
    user_id = USERS[0]["id"]

    response = client.put(f"/api/v1/users/{user_id}", json={"name": "Ivan Petrov"})

    assert response.status_code == 204
    updated = client.get(f"/api/v1/users/{user_id}").json()
    assert updated["name"] == "Ivan Petrov"
    # остальные поля не должны измениться
    assert updated["age"] == USERS[0]["age"]
    assert updated["male"] == USERS[0]["male"]


def test_update_unexisted_user(client):
    """Изменение несуществующего пользователя"""
    response = client.put("/api/v1/users/9999", json={"name": "Nobody"})

    assert response.status_code == 404


def test_delete_user(client):
    """Удаление пользователя"""
    user_id = USERS[1]["id"]

    # В user_backend удаление объявлено на пути "" с user_id как query-параметром
    response = client.delete("/api/v1/users", params={"user_id": user_id})
    assert response.status_code == 204

    assert client.get(f"/api/v1/users/{user_id}").status_code == 404
    # первый пользователь должен остаться
    assert client.get(f"/api/v1/users/{USERS[0]['id']}").status_code == 200


def test_delete_unexisted_user(client):
    """Удаление несуществующего пользователя"""
    response = client.delete("/api/v1/users", params={"user_id": 9999})

    assert response.status_code == 404
