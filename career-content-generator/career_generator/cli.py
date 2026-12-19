"""Command line interface.

    python -m career_generator examples/sample_student.json --offline
    python -m career_generator examples/sample_student.json --out profile.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from .exporters import to_json, to_markdown
from .generator import generate
from .models import StudentInput


def main() -> None:
    load_dotenv()
    ap = argparse.ArgumentParser(description="Generate a personalised career profile for a student.")
    ap.add_argument("input", type=Path, help="Path to a student JSON file")
    ap.add_argument("--offline", action="store_true", help="Use the rule-based engine (no API key needed)")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out", type=Path, help="Write to this file instead of the screen")
    args = ap.parse_args()

    student = StudentInput.model_validate(json.loads(args.input.read_text(encoding="utf-8")))
    try:
        result = generate(student, use_ai=not args.offline)
    except Exception as exc:  # noqa: BLE001 - show a friendly message for any API problem
        print(f"Claude generation failed ({exc}). Falling back to offline mode.", file=sys.stderr)
        result = generate(student, use_ai=False)

    text = to_markdown(result.profile, result.checks) if args.format == "md" else to_json(result.profile, result.checks)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        passed = sum(c.ok for c in result.checks)
        print(f"Saved {args.out} ({result.mode}, {passed}/{len(result.checks)} consistency checks passed)")
    else:
        print(text)


if __name__ == "__main__":
    main()
