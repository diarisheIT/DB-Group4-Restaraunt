-- Restaurant & Table Reservation Finder: one CREATE TABLE per table.
-- Rebuild after every change:  sqlite3 -bail :memory: ".read database/build.sql"

CREATE TABLE districts (
    district_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE
);

CREATE TABLE cuisines (
    cuisine_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE
);

CREATE TABLE diets (
    diet_id INTEGER PRIMARY KEY,
    name    TEXT NOT NULL UNIQUE
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    phone       TEXT NOT NULL UNIQUE,
    email       TEXT NOT NULL UNIQUE
);

-- Each restaurant is in exactly one district and serves one main cuisine.
CREATE TABLE restaurants (
    restaurant_id INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    address       TEXT NOT NULL,
    price_tier    INTEGER NOT NULL CHECK (price_tier BETWEEN 1 AND 4),  -- 1 = $, 4 = $$$$
    district_id   INTEGER NOT NULL REFERENCES districts (district_id),
    cuisine_id    INTEGER NOT NULL REFERENCES cuisines (cuisine_id)
);

-- Many-to-many: which diets a restaurant caters for.
CREATE TABLE restaurant_diets (
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    diet_id       INTEGER NOT NULL REFERENCES diets (diet_id),
    PRIMARY KEY (restaurant_id, diet_id)
);

-- Weak entity of restaurants: table_no is only unique within one restaurant.
CREATE TABLE dining_tables (
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    table_no      INTEGER NOT NULL,
    seats         INTEGER NOT NULL CHECK (seats > 0),
    PRIMARY KEY (restaurant_id, table_no)
);

CREATE TABLE discounts (
    discount_id   INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    description   TEXT NOT NULL,
    percent_off   INTEGER NOT NULL CHECK (percent_off BETWEEN 1 AND 100),
    valid_from    TEXT NOT NULL,  -- 'YYYY-MM-DD'
    valid_to      TEXT NOT NULL
);

-- A reservation books one table for about 2 hours starting at reserved_at.
CREATE TABLE reservations (
    reservation_id INTEGER PRIMARY KEY,
    customer_id    INTEGER NOT NULL REFERENCES customers (customer_id),
    restaurant_id  INTEGER NOT NULL,
    table_no       INTEGER NOT NULL,
    reserved_at    TEXT NOT NULL,  -- 'YYYY-MM-DD HH:MM'
    party_size     INTEGER NOT NULL CHECK (party_size > 0),
    status         TEXT NOT NULL CHECK (status IN ('booked', 'completed', 'cancelled')),
    FOREIGN KEY (restaurant_id, table_no) REFERENCES dining_tables (restaurant_id, table_no)
);

CREATE TABLE reviews (
    review_id     INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers (customer_id),
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    rating        INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    created_at    TEXT NOT NULL   -- 'YYYY-MM-DD'
);
