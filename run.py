
import json
import os
from pathlib import Path
import urllib.error

from src.tasks import TASKS, ADVANCED_TASKS
from src.generator import generate_sql
from src.verifier import verify


OUTPUT = Path("dataset")
OUTPUT.mkdir(exist_ok=True)

attempts = int(os.getenv("ATTEMPTS_PER_TASK", "2"))


def main():
    if not os.getenv("OPENROUTER_API_KEY"):
        raise RuntimeError("Missing OPENROUTER_API_KEY")

    if not os.getenv("OPENROUTER_MODEL"):
        raise RuntimeError("Missing OPENROUTER_MODEL")

    consecutive_rate_limits = 0
    max_rate_limit_errors = 3

    with (
        (OUTPUT / "accepted.jsonl").open(
            "w", encoding="utf-8"
        ) as accepted,
        (OUTPUT / "rejected.jsonl").open(
            "w", encoding="utf-8"
        ) as rejected,
        (OUTPUT / "errors.jsonl").open(
            "w", encoding="utf-8"
        ) as errors
    ):
        selected_tasks = (
            ADVANCED_TASKS
            if os.getenv("TASK_SET") == "advanced"
            else TASKS
        )

        for task in selected_tasks:
            for attempt in range(1, attempts + 1):
                record = {
                    "task_id": task["id"],
                    "question": task["question"],
                    "attempt": attempt,
                    "model": os.environ["OPENROUTER_MODEL"]
                }

                try:
                    sql = generate_sql(task)
                    consecutive_rate_limits = 0

                    record["sql"] = sql

                    result = verify(task, sql)
                    record.update(result)

                    output = accepted if result["passed"] else rejected

                    print(
                        task["id"],
                        attempt,
                        "PASS" if result["passed"] else "FAIL"
                    )

                except Exception as exc:
                    if (
                        isinstance(exc, urllib.error.HTTPError)
                        and exc.code == 429
                    ):
                        consecutive_rate_limits += 1
                    else:
                        consecutive_rate_limits = 0
                    record["reason"] = "generation_error"
                    record["detail"] = str(exc)
                    output = errors

                    print(task["id"], attempt, "ERROR", str(exc))

                output.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )
                output.flush()

                if consecutive_rate_limits >= max_rate_limit_errors:
                    print(
                        "CIRCUIT BREAKER OPEN: "
                        "3 consecutive HTTP 429 failures."
                    )
                    return

if __name__ == "__main__":
    main()
