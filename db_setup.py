# db_setup.py
import sqlite3

def create_db():
    conn = sqlite3.connect("example.db")
    cur = conn.cursor()

    # Drop tables if exist
    cur.execute("DROP TABLE IF EXISTS customers")
    cur.execute("DROP TABLE IF EXISTS orders")
    cur.execute("DROP TABLE IF EXISTS products")

    # Create tables
    cur.execute("""
    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        country TEXT
    );
    """)

    cur.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL
    );
    """)

    cur.execute("""
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        order_date TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """)

    # Insert sample data
    customers = [
        (1, "Alice", "alice@example.com", "India"),
        (2, "Bob", "bob@example.com", "USA"),
        (3, "Carla", "carla@example.com", "UK"),
    ]
    products = [
        (1, "Laptop", "Electronics", 1200.0),
        (2, "Headphones", "Electronics", 150.0),
        (3, "Coffee Mug", "Home", 12.5)
    ]
    orders = [
        (1, 1, 1, 1, "2024-07-01"),
        (2, 1, 2, 2, "2024-07-13"),
        (3, 2, 3, 4, "2024-08-01"),
        (4, 3, 1, 1, "2024-09-10"),
    ]

    cur.executemany("INSERT INTO customers VALUES (?, ?, ?, ?);", customers)
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?);", products)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?);", orders)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_db()
    print("Database example.db created with sample data.")