from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from backend.db.database import get_connection, get_database_path


def create_tables() -> None:
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("DROP TABLE IF EXISTS payments")
        cursor.execute("DROP TABLE IF EXISTS order_items")
        cursor.execute("DROP TABLE IF EXISTS orders")
        cursor.execute("DROP TABLE IF EXISTS products")
        cursor.execute("DROP TABLE IF EXISTS customers")

        cursor.execute(
            """
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                city TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock_quantity INTEGER NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                status TEXT NOT NULL,
                total_amount REAL NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL,
                payment_method TEXT NOT NULL,
                payment_status TEXT NOT NULL,
                paid_at TEXT,
                amount REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
            """
        )

        connection.commit()


def seed_customers() -> None:
    customers = [
        (1, "Aarav Sharma", "aarav.sharma@example.com", "Mumbai", "2024-01-08"),
        (2, "Ananya Iyer", "ananya.iyer@example.com", "Bengaluru", "2024-01-14"),
        (3, "Rohan Mehta", "rohan.mehta@example.com", "Delhi", "2024-02-03"),
        (4, "Priya Nair", "priya.nair@example.com", "Kochi", "2024-02-19"),
        (5, "Kabir Khan", "kabir.khan@example.com", "Hyderabad", "2024-03-06"),
        (6, "Meera Patel", "meera.patel@example.com", "Ahmedabad", "2024-03-18"),
        (7, "Vikram Rao", "vikram.rao@example.com", "Pune", "2024-04-02"),
        (8, "Ishita Sen", "ishita.sen@example.com", "Kolkata", "2024-04-20"),
        (9, "Neha Gupta", "neha.gupta@example.com", "Jaipur", "2024-05-05"),
        (10, "Arjun Reddy", "arjun.reddy@example.com", "Chennai", "2024-05-22"),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO customers (id, name, email, city, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            customers,
        )
        connection.commit()


def seed_products() -> None:
    products = [
        (1, "Noise Smartwatch Pro", "Electronics", 4999.00, 18),
        (2, "boAt Wireless Earbuds", "Electronics", 2499.00, 42),
        (3, "Cotton Kurta Set", "Fashion", 1599.00, 55),
        (4, "Running Shoes", "Fashion", 3299.00, 11),
        (5, "Copper Water Bottle", "Home & Kitchen", 899.00, 64),
        (6, "Pressure Cooker 5L", "Home & Kitchen", 2199.00, 9),
        (7, "Organic Assam Tea", "Grocery", 349.00, 120),
        (8, "Basmati Rice 5kg", "Grocery", 799.00, 80),
        (9, "Yoga Mat", "Fitness", 1199.00, 24),
        (10, "Dumbbell Set 10kg", "Fitness", 2799.00, 7),
        (11, "Study Table Lamp", "Home & Kitchen", 1299.00, 16),
        (12, "Backpack 30L", "Fashion", 1899.00, 33),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO products (id, name, category, price, stock_quantity)
            VALUES (?, ?, ?, ?, ?)
            """,
            products,
        )
        connection.commit()


def seed_orders() -> None:
    orders = [
        (1, 1, "2024-06-02", "delivered", 7498.00),
        (2, 2, "2024-06-15", "delivered", 3798.00),
        (3, 3, "2024-07-04", "delivered", 6598.00),
        (4, 4, "2024-07-22", "cancelled", 2199.00),
        (5, 5, "2024-08-09", "delivered", 1148.00),
        (6, 6, "2024-08-18", "delivered", 5997.00),
        (7, 7, "2024-09-05", "shipped", 2799.00),
        (8, 8, "2024-09-17", "delivered", 3298.00),
        (9, 9, "2024-10-03", "delivered", 2697.00),
        (10, 10, "2024-10-21", "delivered", 7798.00),
        (11, 1, "2024-11-08", "delivered", 1899.00),
        (12, 2, "2024-11-24", "delivered", 3697.00),
        (13, 5, "2024-12-10", "processing", 4999.00),
        (14, 6, "2024-12-20", "delivered", 3598.00),
        (15, 3, "2025-01-12", "delivered", 2499.00),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO orders (id, customer_id, order_date, status, total_amount)
            VALUES (?, ?, ?, ?, ?)
            """,
            orders,
        )
        connection.commit()


def seed_order_items() -> None:
    order_items = [
        (1, 1, 1, 1, 4999.00),
        (2, 1, 2, 1, 2499.00),
        (3, 2, 3, 1, 1599.00),
        (4, 2, 6, 1, 2199.00),
        (5, 3, 4, 2, 3299.00),
        (6, 4, 6, 1, 2199.00),
        (7, 5, 5, 1, 899.00),
        (8, 5, 7, 1, 249.00),
        (9, 6, 3, 2, 1599.00),
        (10, 6, 10, 1, 2799.00),
        (11, 7, 10, 1, 2799.00),
        (12, 8, 11, 1, 1299.00),
        (13, 8, 12, 1, 1999.00),
        (14, 9, 5, 3, 899.00),
        (15, 10, 1, 1, 4999.00),
        (16, 10, 10, 1, 2799.00),
        (17, 11, 12, 1, 1899.00),
        (18, 12, 8, 2, 799.00),
        (19, 12, 6, 1, 2099.00),
        (20, 13, 1, 1, 4999.00),
        (21, 14, 9, 3, 1199.00),
        (22, 15, 2, 1, 2499.00),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO order_items (id, order_id, product_id, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
            """,
            order_items,
        )
        connection.commit()


def seed_payments() -> None:
    payments = [
        (1, 1, "UPI", "paid", "2024-06-02", 7498.00),
        (2, 2, "Credit Card", "paid", "2024-06-15", 3798.00),
        (3, 3, "UPI", "paid", "2024-07-04", 6598.00),
        (4, 4, "Cash on Delivery", "refunded", None, 2199.00),
        (5, 5, "UPI", "paid", "2024-08-09", 1148.00),
        (6, 6, "Debit Card", "paid", "2024-08-18", 5997.00),
        (7, 7, "UPI", "paid", "2024-09-05", 2799.00),
        (8, 8, "Net Banking", "paid", "2024-09-17", 3298.00),
        (9, 9, "UPI", "paid", "2024-10-03", 2697.00),
        (10, 10, "Credit Card", "paid", "2024-10-21", 7798.00),
        (11, 11, "UPI", "paid", "2024-11-08", 1899.00),
        (12, 12, "Debit Card", "paid", "2024-11-24", 3697.00),
        (13, 13, "UPI", "pending", None, 4999.00),
        (14, 14, "Credit Card", "paid", "2024-12-20", 3598.00),
        (15, 15, "UPI", "paid", "2025-01-12", 2499.00),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO payments (
                id,
                order_id,
                payment_method,
                payment_status,
                paid_at,
                amount
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            payments,
        )
        connection.commit()


def seed_database() -> None:
    create_tables()
    seed_customers()
    seed_products()
    seed_orders()
    seed_order_items()
    seed_payments()


if __name__ == "__main__":
    seed_database()
    print("Database seeded successfully.")
    print(f"Database path: {get_database_path().relative_to(get_database_path().parents[1])}")
    print("Tables created: customers, products, orders, order_items, payments")
