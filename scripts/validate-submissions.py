#!/usr/bin/env python3
"""Check every catalog submission for JSON integrity and catalog rules.

Each file must parse as a JSON object with no duplicate keys, and must pass the
same checks the catalog build applies (fields, URLs, filename, ai_usage).

Usage: scripts/validate-submissions.py
"""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBMISSIONS = ROOT / "data" / "submissions"


def reject_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError(f"duplicate key {key!r}")
        seen[key] = value
    return seen


def load_sync_module():
    spec = importlib.util.spec_from_file_location("sync_projects", ROOT / "scripts" / "sync-projects.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    sync = load_sync_module()
    paths = sorted(SUBMISSIONS.glob("*.json"))
    errors = []

    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
            json.loads(text, object_pairs_hook=reject_duplicate_keys)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            errors.append(f"{path.name}: invalid JSON: {error}")
            continue
        try:
            sync.read_project(path)
        except ValueError as error:
            errors.append(str(error))

    if errors:
        print(f"{len(errors)} problem(s) in {len(paths)} submission(s):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(f"{len(paths)} submission(s) valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
