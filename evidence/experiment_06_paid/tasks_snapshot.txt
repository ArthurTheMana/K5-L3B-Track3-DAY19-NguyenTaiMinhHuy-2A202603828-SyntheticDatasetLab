
TASKS = [
    {
        "id": "T01",
        "question": "Find the names of products with price greater than 100.",
        "reference_sql": "SELECT name FROM products WHERE price > 100"
    },
    {
        "id": "T02",
        "question": "Find the names of all Electronics products.",
        "reference_sql": "SELECT name FROM products WHERE category = 'Electronics'"
    },
    {
        "id": "T03",
        "question": "Count the total number of products.",
        "reference_sql": "SELECT COUNT(*) FROM products"
    },
    {
        "id": "T04",
        "question": "Find the names of products that are out of stock.",
        "reference_sql": "SELECT name FROM products WHERE stock = 0"
    },
    {
        "id": "T05",
        "question": "Calculate the total stock of all products.",
        "reference_sql": "SELECT SUM(stock) FROM products"
    },
    {
        "id": "T06",
        "question": "Find the highest product price.",
        "reference_sql": "SELECT MAX(price) FROM products"
    },
    {
        "id": "T07",
        "question": "Count products in each category. Return category and count.",
        "reference_sql": "SELECT category, COUNT(*) FROM products GROUP BY category"
    },
    {
        "id": "T08",
        "question": "Calculate total inventory value for each category. Return category and value.",
        "reference_sql": "SELECT category, SUM(price * stock) FROM products GROUP BY category"
    },
    {
        "id": "T09",
        "question": "Find the names of products priced above the average product price.",
        "reference_sql": "SELECT name FROM products WHERE price > (SELECT AVG(price) FROM products)"
    },
    {
        "id": "T10",
        "question": "Find the names of products with price between 50 and 300 inclusive and stock greater than 10.",
        "reference_sql": "SELECT name FROM products WHERE price BETWEEN 50 AND 300 AND stock > 10"
    }
]


# Experiment 03 - Advanced SQL tasks

ADVANCED_TASKS = [
    {
        "id": "T11",
        "question": (
            "Find the names of products whose price is "
            "higher than the average price of products "
            "in their own category."
        ),
        "reference_sql": """
            SELECT p.name
            FROM products p
            WHERE p.price > (
                SELECT AVG(q.price)
                FROM products q
                WHERE q.category = p.category
            )
        """
    },
    {
        "id": "T12",
        "question": (
            "Find the second highest distinct product price. "
            "Return only the price."
        ),
        "reference_sql": """
            SELECT MAX(price)
            FROM products
            WHERE price < (
                SELECT MAX(price)
                FROM products
            )
        """
    },
    {
        "id": "T13",
        "question": (
            "Find categories whose total inventory value "
            "is greater than the average total inventory "
            "value across all categories. "
            "Return only category names."
        ),
        "reference_sql": """
            SELECT category
            FROM products
            GROUP BY category
            HAVING SUM(price * stock) > (
                SELECT AVG(category_value)
                FROM (
                    SELECT SUM(price * stock)
                        AS category_value
                    FROM products
                    GROUP BY category
                )
            )
        """
    },
    {
        "id": "T14",
        "question": (
            "Find the names of products with the highest "
            "inventory value within their own category. "
            "Inventory value is price multiplied by stock. "
            "Include all tied products."
        ),
        "reference_sql": """
            SELECT p.name
            FROM products p
            WHERE p.price * p.stock = (
                SELECT MAX(q.price * q.stock)
                FROM products q
                WHERE q.category = p.category
            )
        """
    },
    {
        "id": "T15",
        "question": (
            "Find the names of products for which "
            "at least two other products in the same "
            "category have a strictly higher price."
        ),
        "reference_sql": """
            SELECT p.name
            FROM products p
            WHERE (
                SELECT COUNT(*)
                FROM products q
                WHERE q.category = p.category
                AND q.price > p.price
            ) >= 2
        """
    }
]

TASKS.extend(ADVANCED_TASKS)
