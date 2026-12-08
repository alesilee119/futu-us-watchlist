#!/usr/bin/env python3
"""Reject a pretty-printed data/watchlist.json.

The snapshot is one JSON line. indent= puts every symbol on its own line, so a
quote refresh shows up as thousands of changed lines. 9ebf0d2 and b02c735 did
that and were reverted on the next commit.
"""

import json
import sys
from pathlib import Path

DEFAULT_PATH = Path("data/watchlist.json")


def snapshot_error(text: str) -> str | None:
    body = text[:-1] if text.endswith("\n") else text
    if "\n" in body:
        lines = body.count("\n") + 1
        return (
            f"data/watchlist.json must be one JSON line; this copy has {lines}. "
            "Write it with json.dumps(payload) and no indent. "
            "Pretty-printing rewrites every symbol onto its own line and hides the "
            "snapshot diff. 9ebf0d2 grew the file to 5432 lines and b02c735 to 6088; "
            "both were reverted on the next commit."
        )
    try:
        json.loads(body)
    except json.JSONDecodeError as exc:
        return f"data/watchlist.json is not valid JSON ({exc.lineno}:{exc.colno}: {exc.msg})."
    return None


def self_test() -> None:
    one_line = json.dumps({"source": "Futu OpenAPI", "items": [{"code": "US.AAPL"}]})
    pretty = json.dumps({"source": "Futu OpenAPI", "items": [{"code": "US.AAPL"}]}, indent=2)
    assert snapshot_error(one_line) is None
    assert snapshot_error(one_line + "\n") is None
    pretty_error = snapshot_error(pretty)
    assert pretty_error is not None and "one JSON line" in pretty_error
    assert snapshot_error("{") is not None


def main(argv: list[str]) -> int:
    if argv[1:] == ["--self-test"]:
        self_test()
        print("ok")
        return 0
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_PATH
    error = snapshot_error(path.read_text(encoding="utf-8"))
    if error:
        print(error, file=sys.stderr)
        return 1
    print(f"{path} is one line of JSON")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
