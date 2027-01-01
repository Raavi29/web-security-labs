"""The shop's database: tables, and the plants and people it starts with."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL, role TEXT NOT NULL CHECK (role IN ('customer', 'admin')));
CREATE TABLE products (
    id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL, latin TEXT NOT NULL,
    price INTEGER NOT NULL, stock INTEGER NOT NULL, light TEXT NOT NULL, about TEXT NOT NULL);
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id),
    author TEXT NOT NULL, body TEXT NOT NULL);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    summary TEXT NOT NULL, total INTEGER NOT NULL, address TEXT NOT NULL);
CREATE TABLE coupons (code TEXT PRIMARY KEY, percent INTEGER NOT NULL);
CREATE TABLE gift_cards (code TEXT PRIMARY KEY, balance INTEGER NOT NULL);
CREATE TABLE failed_logins (email TEXT NOT NULL, address TEXT NOT NULL, at REAL NOT NULL);
"""

# Money is stored in whole rupees.
PRODUCTS = [
    ("monstera", "Monstera", "Monstera deliciosa", 1450, 12, "Bright, no direct sun",
     "The splits in the leaves come with age and light. Give it a pole and it climbs."),
    ("snake-plant", "Snake plant", "Dracaena trifasciata", 620, 30, "Almost anything",
     "Water it once a month and forget it. Too much care is the usual way to lose one."),
    ("aloe", "Aloe", "Aloe vera", 340, 40, "A sunny sill",
     "Stores water in its leaves. Let the pot dry out completely before the next drink."),
    ("boston-fern", "Boston fern", "Nephrolepis exaltata", 780, 9, "Shade and steam",
     "Happy in a bathroom. Brown tips mean the air is too dry."),
    ("string-of-pearls", "String of pearls", "Curio rowleyanus", 890, 7, "Bright",
     "Each bead is a leaf. Hang it high, because it grows down and not up."),
    ("peace-lily", "Peace lily", "Spathiphyllum wallisii", 560, 18, "Low light",
     "Droops when it is thirsty and stands up again within the hour."),
    ("golden-barrel", "Golden barrel", "Kroenleinia grusonii", 1120, 5, "Full sun",
     "Slow. The one on your table today will be the same size next year."),
    ("rubber-plant", "Rubber plant", "Ficus elastica", 980, 14, "Bright",
     "Wipe the dust off its leaves and it grows faster. It drops them if you move it around."),
]
REVIEWS = [
    (1, "Mina", "Arrived with two new leaves already opening."),
    (2, "Dev", "Went away for six weeks. It did not notice."),
    (4, "Mina", "Lives next to the shower now and has doubled."),
]
# These passwords are weak on purpose. They belong to nobody.
PEOPLE = [
    ("Asha", "asha@glasshouse.test", "greenhouse", "admin"),
    ("Mina", "mina@example.test", "sunflower", "customer"),
    ("Dev", "dev@example.test", "monsoon", "customer"),
]
ORDERS = [
    (1001, 2, "1 x Monstera", 1450, "14 Canal Road, Dehradun"),
    (1002, 3, "2 x Snake plant", 1240, "7 Lake View, Nainital"),
]


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def create(path, hash_password):
    """Build a fresh shop. Any old database at this path is replaced."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    db = connect(path)
    db.execute("PRAGMA journal_mode = WAL")
    db.executescript(SCHEMA)
    db.executemany(
        "INSERT INTO products (slug, name, latin, price, stock, light, about) "
        "VALUES (?,?,?,?,?,?,?)",
        PRODUCTS)
    db.executemany("INSERT INTO reviews (product_id, author, body) VALUES (?,?,?)", REVIEWS)
    db.executemany(
        "INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
        [(name, email, hash_password(password), role) for name, email, password, role in PEOPLE])
    db.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", ORDERS)
    db.execute("INSERT INTO coupons VALUES ('MONSOON10', 10)")
    db.execute("INSERT INTO gift_cards VALUES ('FERN-500', 500)")
    db.commit()
    db.close()
