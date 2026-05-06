-- =============================================================================
-- FILE: 01_schema_setup.sql
-- PURPOSE: Define the schema for the Olist Brazilian E-Commerce dataset.
--          Run this once to create all tables before loading data from CSVs.
-- DATABASE: SQLite (compatible with PostgreSQL with minor type adjustments)
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Drop tables in reverse dependency order (safe re-run)
-- -----------------------------------------------------------------------------
DROP TABLE IF EXISTS order_reviews;
DROP TABLE IF EXISTS order_payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS product_category_name_translation;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS geolocation;


-- -----------------------------------------------------------------------------
-- Table: geolocation
-- -----------------------------------------------------------------------------
CREATE TABLE geolocation (
    geolocation_zip_code_prefix  TEXT,
    geolocation_lat              REAL,
    geolocation_lng              REAL,
    geolocation_city             TEXT,
    geolocation_state            TEXT
);


-- -----------------------------------------------------------------------------
-- Table: customers
-- -----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id              TEXT PRIMARY KEY,
    customer_unique_id       TEXT NOT NULL,
    customer_zip_code_prefix TEXT,
    customer_city            TEXT,
    customer_state           TEXT
);


-- -----------------------------------------------------------------------------
-- Table: sellers
-- -----------------------------------------------------------------------------
CREATE TABLE sellers (
    seller_id              TEXT PRIMARY KEY,
    seller_zip_code_prefix TEXT,
    seller_city            TEXT,
    seller_state           TEXT
);


-- -----------------------------------------------------------------------------
-- Table: product_category_name_translation
-- -----------------------------------------------------------------------------
CREATE TABLE product_category_name_translation (
    product_category_name         TEXT PRIMARY KEY,
    product_category_name_english TEXT
);


-- -----------------------------------------------------------------------------
-- Table: products
-- -----------------------------------------------------------------------------
CREATE TABLE products (
    product_id                   TEXT PRIMARY KEY,
    product_category_name        TEXT,
    product_name_lenght          INTEGER,   -- original Olist column name (typo retained)
    product_description_lenght   INTEGER,
    product_photos_qty           INTEGER,
    product_weight_g             REAL,
    product_length_cm            REAL,
    product_height_cm            REAL,
    product_width_cm             REAL,
    FOREIGN KEY (product_category_name)
        REFERENCES product_category_name_translation(product_category_name)
);


-- -----------------------------------------------------------------------------
-- Table: orders
-- -----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id                          TEXT PRIMARY KEY,
    customer_id                       TEXT NOT NULL,
    order_status                      TEXT,
    order_purchase_timestamp          TEXT,   -- stored as ISO text; cast to DATETIME in queries
    order_approved_at                 TEXT,
    order_delivered_carrier_date      TEXT,
    order_delivered_customer_date     TEXT,
    order_estimated_delivery_date     TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);


-- -----------------------------------------------------------------------------
-- Table: order_items
-- -----------------------------------------------------------------------------
CREATE TABLE order_items (
    order_id             TEXT NOT NULL,
    order_item_id        INTEGER NOT NULL,
    product_id           TEXT NOT NULL,
    seller_id            TEXT NOT NULL,
    shipping_limit_date  TEXT,
    price                REAL,
    freight_value        REAL,
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id)  REFERENCES sellers(seller_id)
);


-- -----------------------------------------------------------------------------
-- Table: order_payments
-- -----------------------------------------------------------------------------
CREATE TABLE order_payments (
    order_id              TEXT NOT NULL,
    payment_sequential    INTEGER NOT NULL,
    payment_type          TEXT,
    payment_installments  INTEGER,
    payment_value         REAL,
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);


-- -----------------------------------------------------------------------------
-- Table: order_reviews
-- -----------------------------------------------------------------------------
CREATE TABLE order_reviews (
    review_id               TEXT,
    order_id                TEXT NOT NULL,
    review_score            INTEGER,
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TEXT,
    review_answer_timestamp TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);


-- =============================================================================
-- END OF SCHEMA SETUP
-- =============================================================================
