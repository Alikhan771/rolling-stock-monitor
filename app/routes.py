"""
REST API эндпоинты.

Разделены на 4 логические группы:
- /locomotives   — учёт локомотивов
- /wagons        — учёт вагонов
- /cameras       — статус камер видеонаблюдения
- /gps           — GPS-координаты подвижного состава
"""

from flask import Blueprint, jsonify, request, abort

from .db import get_db

bp = Blueprint("api", __name__)


# ---------- Локомотивы ----------

@bp.get("/locomotives")
def list_locomotives():
    db = get_db()
    rows = db.execute("SELECT * FROM locomotives").fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/locomotives")
def create_locomotive():
    data = request.get_json(silent=True) or {}
    inventory_number = data.get("inventory_number")
    model = data.get("model")

    if not inventory_number or not model:
        # Простая валидация входных данных
        abort(400, description="Поля 'inventory_number' и 'model' обязательны")

    db = get_db()
    cursor = db.execute(
        "INSERT INTO locomotives (inventory_number, model) VALUES (?, ?)",
        (inventory_number, model),
    )
    db.commit()
    return jsonify({"id": cursor.lastrowid, "inventory_number": inventory_number, "model": model}), 201


# ---------- Вагоны ----------

@bp.get("/wagons")
def list_wagons():
    db = get_db()
    rows = db.execute("SELECT * FROM wagons").fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/wagons")
def create_wagon():
    data = request.get_json(silent=True) or {}
    inventory_number = data.get("inventory_number")
    cargo_type = data.get("cargo_type")
    locomotive_id = data.get("locomotive_id")

    if not inventory_number or not cargo_type:
        abort(400, description="Поля 'inventory_number' и 'cargo_type' обязательны")

    db = get_db()
    cursor = db.execute(
        "INSERT INTO wagons (inventory_number, cargo_type, locomotive_id) VALUES (?, ?, ?)",
        (inventory_number, cargo_type, locomotive_id),
    )
    db.commit()
    return jsonify({
        "id": cursor.lastrowid,
        "inventory_number": inventory_number,
        "cargo_type": cargo_type,
        "locomotive_id": locomotive_id,
    }), 201


# ---------- Камеры видеонаблюдения ----------

@bp.get("/cameras")
def list_cameras():
    """Возвращает список камер. Можно отфильтровать по статусу: /cameras?status=offline"""
    db = get_db()
    status = request.args.get("status")

    if status:
        rows = db.execute("SELECT * FROM cameras WHERE status = ?", (status,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM cameras").fetchall()

    return jsonify([dict(row) for row in rows])


@bp.patch("/cameras/<int:camera_id>/status")
def update_camera_status(camera_id):
    """Обновляет статус камеры (используется при периодической проверке камер IT-отделом)."""
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    if new_status not in ("online", "offline", "maintenance"):
        abort(400, description="Статус должен быть одним из: online, offline, maintenance")

    db = get_db()
    db.execute(
        "UPDATE cameras SET status = ?, last_checked = datetime('now') WHERE id = ?",
        (new_status, camera_id),
    )
    db.commit()

    row = db.execute("SELECT * FROM cameras WHERE id = ?", (camera_id,)).fetchone()
    if row is None:
        abort(404, description="Камера с таким id не найдена")

    return jsonify(dict(row))


# ---------- GPS-координаты ----------

@bp.post("/gps")
def report_gps_position():
    """Приём GPS-координаты от трекера, установленного на локомотиве."""
    data = request.get_json(silent=True) or {}
    locomotive_id = data.get("locomotive_id")
    latitude = data.get("latitude")
    longitude = data.get("longitude")

    if locomotive_id is None or latitude is None or longitude is None:
        abort(400, description="Поля 'locomotive_id', 'latitude', 'longitude' обязательны")

    db = get_db()
    cursor = db.execute(
        "INSERT INTO gps_positions (locomotive_id, latitude, longitude) VALUES (?, ?, ?)",
        (locomotive_id, latitude, longitude),
    )
    db.commit()
    return jsonify({"id": cursor.lastrowid}), 201


@bp.get("/gps/<int:locomotive_id>/last")
def last_known_position(locomotive_id):
    """Возвращает последнюю известную GPS-позицию локомотива (используется диспетчером)."""
    db = get_db()
    row = db.execute(
        """
        SELECT * FROM gps_positions
        WHERE locomotive_id = ?
        ORDER BY recorded_at DESC
        LIMIT 1
        """,
        (locomotive_id,),
    ).fetchone()

    if row is None:
        abort(404, description="Данные GPS для этого локомотива отсутствуют")

    return jsonify(dict(row))
