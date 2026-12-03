
import sqlite3


class SQLEnvironment:
    """SQLite environment for synthetic SQL tasks."""

    def __init__(self):
        self.conn = None
        self.reset()

    def reset(self):
        """Reset the database to its initial state."""

        if self.conn is not None:
            self.conn.close()

        self.conn = sqlite3.connect(":memory:")

        self.conn.executescript("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL
            );

            INSERT INTO products VALUES
                (1, 'Laptop', 'Electronics', 1200, 10),
                (2, 'Mouse', 'Electronics', 25, 50),
                (3, 'Keyboard', 'Electronics', 80, 30),
                (4, 'Monitor', 'Electronics', 300, 15),
                (5, 'Chair', 'Furniture', 150, 20),
                (6, 'Desk', 'Furniture', 250, 8),
                (7, 'Notebook', 'Stationery', 5, 100),
                (8, 'Pen', 'Stationery', 2, 200),
                (9, 'Headphones', 'Electronics', 100, 25),
                (10, 'Bookshelf', 'Furniture', 180, 0);
        """)

        self.conn.commit()

        # Prevent model-generated queries from modifying data.
        self.conn.execute("PRAGMA query_only = ON")

    def execute(self, query):
        """Execute a read-only SQL query."""

        cursor = self.conn.execute(query)
        return cursor.fetchall()

    def close(self):
        """Close the environment."""

        if self.conn is not None:
            self.conn.close()
            self.conn = None
