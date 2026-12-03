
import pytest
import sqlite3

from src.environment import SQLEnvironment


def test_initial_database():
    env = SQLEnvironment()

    try:
        assert env.execute(
            "SELECT COUNT(*) FROM products"
        ) == [(10,)]
    finally:
        env.close()


def test_reset():
    env = SQLEnvironment()

    try:
        env.reset()
        assert env.execute(
            "SELECT COUNT(*) FROM products"
        ) == [(10,)]
    finally:
        env.close()


def test_read_only():
    env = SQLEnvironment()

    try:
        with pytest.raises(sqlite3.Error):
            env.execute("DELETE FROM products")
    finally:
        env.close()
