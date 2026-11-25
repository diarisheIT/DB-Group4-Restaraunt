-- TableFinder HK: one CREATE TABLE per entity/relationship in the ER diagram.
-- Rebuild after every change:  sqlite3 -bail :memory: ".read database/build.sql"

CREATE TABLE district (
    district_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE
);

CREATE TABLE cuisine (
    cuisine_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE
);

CREATE TABLE diet (
    diet_id INTEGER PRIMARY KEY,
    name    TEXT NOT NULL UNIQUE
);

CREATE TABLE customer (
    customer_id INTEGER PRIMARY KEY,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    phone       TEXT NOT NULL UNIQUE
);

-- District "contains" Restaurant: 1 to 0..*, every restaurant is in exactly one district.
CREATE TABLE restaurant (
    restaurant_id INTEGER PRIMARY KEY,
    district_id   INTEGER NOT NULL REFERENCES district (district_id),
    name          TEXT NOT NULL,
    address       TEXT NOT NULL,
    price_tier    INTEGER NOT NULL CHECK (price_tier BETWEEN 1 AND 4),  -- 1 = $, 4 = $$$$
    is_partner    INTEGER NOT NULL CHECK (is_partner IN (0, 1))         -- boolean
);

-- Many-to-many: Restaurant "offers" Cuisine.
CREATE TABLE restaurant_cuisine (
    restaurant_id INTEGER NOT NULL REFERENCES restaurant (restaurant_id),
    cuisine_id    INTEGER NOT NULL REFERENCES cuisine (cuisine_id),
    PRIMARY KEY (restaurant_id, cuisine_id)
);

-- Many-to-many: Restaurant "supports" Diet.
CREATE TABLE restaurant_diet (
    restaurant_id INTEGER NOT NULL REFERENCES restaurant (restaurant_id),
    diet_id       INTEGER NOT NULL REFERENCES diet (diet_id),
    PRIMARY KEY (restaurant_id, diet_id)
);

-- Restaurant "has" DiningTable: table_number is unique only within one restaurant.
CREATE TABLE dining_table (
    table_id      INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL REFERENCES restaurant (restaurant_id),
    table_number  TEXT NOT NULL,
    capacity      INTEGER NOT NULL CHECK (capacity > 0),
    UNIQUE (restaurant_id, table_number)
);

-- Customer "makes" Reservation; DiningTable "is booked for" Reservation.
CREATE TABLE reservation (
    reservation_id   INTEGER PRIMARY KEY,
    customer_id      INTEGER NOT NULL REFERENCES customer (customer_id),
    table_id         INTEGER NOT NULL REFERENCES dining_table (table_id),
    reservation_date TEXT NOT NULL,  -- 'YYYY-MM-DD'
    start_time       TEXT NOT NULL,  -- 'HH:MM' (zero-padded, so text comparison orders correctly)
    end_time         TEXT NOT NULL,
    party_size       INTEGER NOT NULL CHECK (party_size > 0),
    status           TEXT NOT NULL CHECK (status IN ('confirmed', 'completed', 'cancelled')),
    CHECK (end_time > start_time)
);

-- Customer "writes" Review; Restaurant "receives" Review.
CREATE TABLE review (
    review_id     INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customer (customer_id),
    restaurant_id INTEGER NOT NULL REFERENCES restaurant (restaurant_id),
    rating        REAL NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    created_at    TEXT NOT NULL  -- 'YYYY-MM-DD HH:MM:SS'
);
