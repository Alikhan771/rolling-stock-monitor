"""
Тесты для API. Запуск: pytest -v

Для каждого теста создаётся отдельная временная база данных,
поэтому тесты не влияют друг на друга и на "боевую" базу.
"""

import os
import tempfile

import pytest

from app import create_app
from app.db import get_db, init_db_schema


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()

    app = create_app({
        "TESTING": True,
        "DATABASE": db_path,
    })

    with app.app_context():
        init_db_schema(get_db())

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


def test_create_and_list_locomotive(client):
    response = client.post("/locomotives", json={
        "inventory_number": "LOC-001",
        "model": "ТЭМ2",
    })
    assert response.status_code == 201

    response = client.get("/locomotives")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["inventory_number"] == "LOC-001"


def test_create_locomotive_requires_fields(client):
    response = client.post("/locomotives", json={"inventory_number": "LOC-002"})
    assert response.status_code == 400


def test_create_wagon_linked_to_locomotive(client):
    loco = client.post("/locomotives", json={
        "inventory_number": "LOC-010",
        "model": "ТЭМ7",
    }).get_json()

    response = client.post("/wagons", json={
        "inventory_number": "WGN-010",
        "cargo_type": "нефтепродукты",
        "locomotive_id": loco["id"],
    })
    assert response.status_code == 201
    assert response.get_json()["locomotive_id"] == loco["id"]


def test_camera_status_update(client):
    db_response = client.get("/cameras")
    assert db_response.status_code == 200

    # напрямую вставим тестовую камеру через приложение
    with client.application.app_context():
        db = get_db()
        cursor = db.execute(
            "INSERT INTO cameras (location, status) VALUES (?, ?)",
            ("Погрузочная площадка №1", "online"),
        )
        db.commit()
        camera_id = cursor.lastrowid

    response = client.patch(f"/cameras/{camera_id}/status", json={"status": "offline"})
    assert response.status_code == 200
    assert response.get_json()["status"] == "offline"


def test_camera_status_rejects_invalid_value(client):
    response = client.patch("/cameras/1/status", json={"status": "broken"})
    assert response.status_code == 400


def test_gps_report_and_last_position(client):
    loco = client.post("/locomotives", json={
        "inventory_number": "LOC-020",
        "model": "2ТЭ10",
    }).get_json()

    client.post("/gps", json={
        "locomotive_id": loco["id"],
        "latitude": 47.1164,
        "longitude": 51.8833,
    })

    response = client.get(f"/gps/{loco['id']}/last")
    assert response.status_code == 200
    data = response.get_json()
    assert data["latitude"] == 47.1164


def test_last_position_not_found_for_unknown_locomotive(client):
    response = client.get("/gps/9999/last")
    assert response.status_code == 404
