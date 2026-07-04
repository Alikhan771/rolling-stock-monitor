# Rolling Stock Monitoring System

Небольшой backend-сервис для учёта подвижного состава (локомотивов и вагонов),
их GPS-координат и статуса камер видеонаблюдения на объектах.

Проект был разработан в рамках производственной практики в **ТОО «Доссор Сервис»**
(отдел Backend Development) как учебный прототип части внутренней системы мониторинга,
используемой компанией для обеспечения безопасности грузоперевозок.

## Стек

- Python 3.12
- Flask (веб-фреймворк)
- SQLite (встроенная база данных, без установки отдельного сервера)
- pytest (тестирование)

## Архитектура

```
                +-------------------+
                |     Клиент /      |
                |  Диспетчерский    |
                |      пункт        |
                +---------+---------+
                          |
                          v  HTTP (JSON)
                +-------------------+
                |   Flask API       |
                |  (app/routes.py)  |
                +---------+---------+
                          |
                          v
                +-------------------+
                |   app/db.py       |
                | (слой доступа к   |
                |   базе данных)    |
                +---------+---------+
                          |
                          v
                +-------------------+
                |  SQLite database  |
                |  rolling_stock.   |
                |     sqlite        |
                +-------------------+
```

## Схема базы данных (ER)

```
locomotives                wagons
------------                ------------
id (PK)                     id (PK)
inventory_number             inventory_number
model                        cargo_type
status                       locomotive_id (FK -> locomotives.id)

cameras                     gps_positions
------------                ------------
id (PK)                     id (PK)
location                    locomotive_id (FK -> locomotives.id)
status                      latitude
last_checked                longitude
                             recorded_at
```

## Установка и запуск

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

export FLASK_APP=app            # Windows (PowerShell): $env:FLASK_APP="app"
flask init-db                   # создаёт таблицы в instance/rolling_stock.sqlite
flask run
```

Сервер будет доступен на `http://127.0.0.1:5000`.

## Запуск тестов

```bash
pytest -v
```

## API

| Метод | Путь | Описание |
|---|---|---|
| GET | `/locomotives` | список всех локомотивов |
| POST | `/locomotives` | добавить локомотив |
| GET | `/wagons` | список всех вагонов |
| POST | `/wagons` | добавить вагон (можно привязать к локомотиву) |
| GET | `/cameras?status=offline` | список камер, опционально фильтр по статусу |
| PATCH | `/cameras/<id>/status` | обновить статус камеры (online/offline/maintenance) |
| POST | `/gps` | зафиксировать GPS-координату локомотива |
| GET | `/gps/<locomotive_id>/last` | последняя известная позиция локомотива |

### Пример запроса

```bash
curl -X POST http://127.0.0.1:5000/locomotives \
  -H "Content-Type: application/json" \
  -d '{"inventory_number": "LOC-001", "model": "ТЭМ2"}'
```

## Дальнейшее развитие

- Авторизация и разграничение доступа для диспетчеров
- Веб-интерфейс для отображения позиций на карте
- Уведомления при переходе камеры в статус `offline`
