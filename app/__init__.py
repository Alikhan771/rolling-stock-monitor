"""
Rolling Stock Monitoring System
--------------------------------
Небольшой backend-сервис для учёта подвижного состава (локомотивов и вагонов),
их GPS-координат и статуса камер видеонаблюдения.

Стек: Flask + SQLite (без внешних сервисов, чтобы проект можно было
запустить локально одной командой).
"""

import os
from flask import Flask

from .db import init_db, close_db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "rolling_stock.sqlite"),
    )

    if test_config is not None:
        # Позволяет тестам подставлять свою (временную) базу данных
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    # Регистрируем закрытие соединения с БД после каждого запроса
    app.teardown_appcontext(close_db)

    # Команда `flask --app app init-db` создаёт таблицы
    app.cli.add_command(init_db)

    from . import routes
    app.register_blueprint(routes.bp)

    return app
