
import sqlite3
from collections import Counter

from src.environment import SQLEnvironment


def authorize(action, arg1, arg2, database, source):
    """Allow read-only SQL operations."""
    allowed = {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
    }

    if action not in allowed:
        return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_READ:
        if arg1 != "products":
            return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_FUNCTION:
        functions = {
            "count", "sum", "avg", "min", "max",
            "round", "abs", "total", "coalesce",
            "lower", "upper", "length", "like"
        }

        if (arg2 or "").lower() not in functions:
            return sqlite3.SQLITE_DENY

    return sqlite3.SQLITE_OK


def verify(task, candidate_sql):
    """Verify SQL results against reference results."""

    if not isinstance(candidate_sql, str):
        return {
            "passed": False,
            "reason": "invalid_input"
        }

    candidate_sql = candidate_sql.strip()

    if not candidate_sql:
        return {
            "passed": False,
            "reason": "empty_query"
        }

    # Check against the original and modified datasets.
    for variant in range(3):
        env = SQLEnvironment()

        try:
            if variant > 0:
                env.conn.execute("PRAGMA query_only = OFF")

                env.conn.execute(
                    "UPDATE products SET price = price + id * ?",
                    (variant * 20,)
                )

                env.conn.execute(
                    "UPDATE products SET stock = (stock + id) % 17"
                )

                env.conn.execute(
                    "INSERT INTO products VALUES (?, ?, ?, ?, ?)",
                    (
                        10 + variant,
                        f"Extra Product {variant}",
                        "Electronics",
                        100 * variant,
                        0
                    )
                )

                env.conn.commit()
                env.conn.execute("PRAGMA query_only = ON")

            expected = env.execute(task["reference_sql"])

            # Restrict candidate queries.
            env.conn.set_authorizer(authorize)

            # Stop excessively expensive queries.
            remaining = 100

            def progress():
                nonlocal remaining
                remaining -= 1
                return int(remaining <= 0)

            env.conn.set_progress_handler(progress, 1000)

            actual = env.execute(candidate_sql)

            # Compare rows, preserving duplicate counts.
            if Counter(actual) != Counter(expected):
                return {
                    "passed": False,
                    "reason": "result_mismatch",
                    "variant": variant,
                    "expected": expected,
                    "actual": actual
                }

        except sqlite3.Error as exc:
            return {
                "passed": False,
                "reason": "sql_error",
                "detail": str(exc)
            }

        finally:
            env.close()

    return {
        "passed": True,
        "reason": "correct_result",
        "variants_checked": 3
    }
