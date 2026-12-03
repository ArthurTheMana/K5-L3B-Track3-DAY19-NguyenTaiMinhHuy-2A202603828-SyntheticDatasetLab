
import pytest

from src.tasks import TASKS
from src.verifier import verify


@pytest.mark.parametrize("task", TASKS)
def test_reference_sql(task):
    result = verify(task, task["reference_sql"])
    assert result["passed"] is True
    assert result["variants_checked"] == 3


def test_wrong_query():
    result = verify(TASKS[0], "SELECT name FROM products")
    assert result["passed"] is False


def test_empty_query():
    result = verify(TASKS[0], "")
    assert result["passed"] is False


def test_invalid_sql():
    result = verify(TASKS[0], "SELECT invalid_column FROM products")
    assert result["passed"] is False


def test_equivalent_query():
    result = verify(
        TASKS[0],
        "SELECT name FROM products WHERE 100 < price"
    )
    assert result["passed"] is True
