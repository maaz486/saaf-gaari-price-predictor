PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS locations (
    location_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS cars (
    car_id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    variant TEXT,
    year INTEGER NOT NULL,
    fuel_type TEXT,
    transmission TEXT,
    engine_cc REAL,
    UNIQUE(brand, model, variant, year, fuel_type, transmission, engine_cc)
);

CREATE TABLE IF NOT EXISTS listings (
    listing_id INTEGER PRIMARY KEY,
    car_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    mileage_km REAL NOT NULL,
    price_pkr REAL NOT NULL,
    FOREIGN KEY (car_id) REFERENCES cars(car_id),
    FOREIGN KEY (location_id) REFERENCES locations(location_id)
);
