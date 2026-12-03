
import json
from pathlib import Path
from collections import Counter


def load_records(filename):
    path = Path("dataset") / filename

    if not path.exists():
        return []

    return [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def main():
    accepted = load_records("accepted.jsonl")
    rejected = load_records("rejected.jsonl")
    errors = load_records("errors.jsonl")

    passed = len(accepted)
    failed = len(rejected)
    total = passed + failed
    attempted = total + len(errors)

    pass_tasks = Counter(
        r["task_id"] for r in accepted
    )
    fail_tasks = Counter(
        r["task_id"] for r in rejected
    )

    mixed = set(pass_tasks) & set(fail_tasks)
    observed_tasks = set(pass_tasks) | set(fail_tasks)

    metrics = {
        "attempted": attempted,
        "verified": total,
        "accepted": passed,
        "rejected": failed,
        "generation_errors": len(errors),
        "pass_rate": round(passed / total, 4) if total else None,
        "rejection_rate": round(failed / total, 4) if total else None,
        "mixed_tasks": sorted(mixed),
        "mixed_task_count": len(mixed),
        "observed_tasks": len(observed_tasks),
        "mixed_task_rate": (
            round(len(mixed) / len(observed_tasks), 4)
            if observed_tasks else None
        ),
        "rejection_reasons": dict(
            Counter(r["reason"] for r in rejected)
        )
    }

    print(json.dumps(metrics, indent=2))

    Path("evidence").mkdir(exist_ok=True)

    Path("evidence/metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
