"""
Слой работы с базой данных.

Используем встроенный sqlite3, чтобы проект можно было запустить
без установки СУБД. Все SQL-запросы вынесены в schema.sql.
"""

import sqlite3
import click
from flask import current_app, g


def get_db():
    """Возвращает соединение с БД для текущего запроса (создаёт при первом обращении)."""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row  # позволяет обращаться к колонкам по имени
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db_schema(db):
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db():
    """Создаёт таблицы заново (используется при первом запуске / в тестах)."""
    db = get_db()
    init_db_schema(db)
    click.echo("База данных инициализирована.")
