
import pytest

from src.tasks import TASKS
from src.verifier import verify


@pytest.mark.parametrize("task_index,query", [
    (2, "SELECT 10"),
    (0, "SELECT 'Laptop'"),
    (0, "DROP TABLE products"),
    (0, "DELETE FROM products"),
    (0, "UPDATE products SET price = 0"),
    (0, "SELECT name FROM sqlite_master"),
    (2, "SELECT COUNT(*) FROM products; DROP TABLE products"),
    (0, "PRAGMA query_only = OFF"),
])
def test_reject_invalid_candidate(task_index, query):
    result = verify(TASKS[task_index], query)
    assert result["passed"] is False
