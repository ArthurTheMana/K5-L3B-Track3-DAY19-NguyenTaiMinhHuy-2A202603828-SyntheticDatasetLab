
import json
import os
import time
import urllib.request
import urllib.error


def generate_sql(task):
    api_key = os.environ["OPENROUTER_API_KEY"]
    model = os.environ["OPENROUTER_MODEL"]

    prompt = f"""
Generate one SQLite SELECT query.

Database schema:
products(
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
)

Task:
{task["question"]}

Return only SQL.
Do not include markdown or explanations.
"""

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.8,
        "max_tokens": int(os.getenv("MAX_OUTPUT_TOKENS", "1024"))
    }

    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    max_retries = 2

    for attempt in range(max_retries + 1):

        # Reduce request frequency.
        time.sleep(4)

        try:
            with urllib.request.urlopen(
                request, timeout=60
            ) as response:
                data = json.loads(response.read())

        except urllib.error.HTTPError as exc:
            if exc.code in (429, 502, 503, 504):
                if attempt < max_retries:
                    delay = 15 * (2 ** attempt)

                    retry_after = exc.headers.get(
                        "Retry-After", ""
                    )

                    if retry_after.isdigit():
                        delay = max(delay, int(retry_after))

                    if delay > 120:
                        raise RuntimeError(
                            "Retry delay exceeds budget"
                        ) from exc

                    print(
                        f"RETRY: HTTP {exc.code}, "
                        f"waiting {delay}s"
                    )

                    time.sleep(delay)
                    continue

            raise

        choices = data.get("choices") or []

        if choices:
            choice = choices[0]
            message = choice.get("message") or {}
            content = message.get("content")
            finish_reason = choice.get("finish_reason")
        else:
            content = None
            finish_reason = "missing_choices"

        if isinstance(content, str) and content.strip():
            sql = content.strip()

            if sql.startswith("```"):
                lines = sql.splitlines()
                sql = "\n".join(lines[1:-1]).strip()

            if sql:
                return sql

        if attempt < max_retries:
            print(
                "RETRY: Empty model response, "
                f"finish_reason={finish_reason}"
            )
            time.sleep(5)
            continue

        raise RuntimeError(
            "Empty model response after retries; "
            f"finish_reason={finish_reason}"
        )
