
import json
import urllib.error
from unittest.mock import Mock

import run


def configure_runner(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENROUTER_API_KEY", "mock-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "mock-model")
    monkeypatch.setenv("TASK_SET", "advanced")

    monkeypatch.setattr(run, "OUTPUT", tmp_path)
    monkeypatch.setattr(run, "attempts", 3)


def rate_limit_error():
    return urllib.error.HTTPError(
        url="https://example.invalid",
        code=429,
        msg="Too Many Requests",
        hdrs={},
        fp=None
    )


def test_circuit_breaker_stops_after_three_errors(
    monkeypatch, tmp_path, capsys
):
    configure_runner(monkeypatch, tmp_path)

    mock_generator = Mock(
        side_effect=rate_limit_error()
    )

    monkeypatch.setattr(
        run, "generate_sql", mock_generator
    )

    run.main()

    assert mock_generator.call_count == 3

    records = [
        json.loads(line)
        for line in (
            tmp_path / "errors.jsonl"
        ).read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 3
    assert all(
        r["reason"] == "generation_error"
        for r in records
    )

    assert "CIRCUIT BREAKER OPEN" in capsys.readouterr().out


def test_success_resets_rate_limit_counter(
    monkeypatch, tmp_path, capsys
):
    configure_runner(monkeypatch, tmp_path)

    mock_generator = Mock(side_effect=[
        rate_limit_error(),
        rate_limit_error(),
        run.ADVANCED_TASKS[0]["reference_sql"],
        rate_limit_error(),
        rate_limit_error(),
        rate_limit_error(),
    ])

    monkeypatch.setattr(
        run, "generate_sql", mock_generator
    )

    run.main()

    assert mock_generator.call_count == 6

    accepted = (
        tmp_path / "accepted.jsonl"
    ).read_text(encoding="utf-8").splitlines()

    errors = (
        tmp_path / "errors.jsonl"
    ).read_text(encoding="utf-8").splitlines()

    assert len(accepted) == 1
    assert len(errors) == 5

    assert "CIRCUIT BREAKER OPEN" in capsys.readouterr().out


def test_advanced_task_selection(monkeypatch, tmp_path):
    configure_runner(monkeypatch, tmp_path)

    mock_generator = Mock(
        side_effect=lambda task: task["reference_sql"]
    )

    monkeypatch.setattr(
        run, "generate_sql", mock_generator
    )

    run.main()

    assert mock_generator.call_count == 15

    selected_ids = {
        call.args[0]["id"]
        for call in mock_generator.call_args_list
    }

    assert selected_ids == {
        "T11", "T12", "T13", "T14", "T15"
    }
