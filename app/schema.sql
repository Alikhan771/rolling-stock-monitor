-- Схема базы данных системы мониторинга подвижного состава

DROP TABLE IF EXISTS gps_positions;
DROP TABLE IF EXISTS cameras;
DROP TABLE IF EXISTS wagons;
DROP TABLE IF EXISTS locomotives;

-- Локомотивы компании
CREATE TABLE locomotives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inventory_number TEXT NOT NULL UNIQUE,   -- инвентарный номер локомотива
    model TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'    -- active | maintenance | out_of_service
);

-- Вагоны, каждый может быть прикреплён к локомотиву
CREATE TABLE wagons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inventory_number TEXT NOT NULL UNIQUE,
    cargo_type TEXT NOT NULL,
    locomotive_id INTEGER,
    FOREIGN KEY (locomotive_id) REFERENCES locomotives (id)
);

-- Камеры видеонаблюдения, установленные на объектах / подвижном составе
CREATE TABLE cameras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT NOT NULL,                  -- например: "Погрузочная площадка №2"
    status TEXT NOT NULL DEFAULT 'online',    -- online | offline | maintenance
    last_checked TEXT NOT NULL DEFAULT (datetime('now'))
);

-- История GPS-координат локомотивов
CREATE TABLE gps_positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    locomotive_id INTEGER NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    recorded_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (locomotive_id) REFERENCES locomotives (id)
);
