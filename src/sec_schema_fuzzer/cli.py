"""CLI for sec-schema-fuzzer."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import generate_cases


def build_parser():
    p = argparse.ArgumentParser(
        prog="sec-schema-fuzzer",
        description="Generate deterministic boundary and malformed payloads.",
    )
    p.add_argument("--schema", type=Path, required=True)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--per-field", type=int, default=3)
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        cases = generate_cases(schema, seed=args.seed, per_field=args.per_field)
        text = json.dumps(cases, indent=2, ensure_ascii=False)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {len(cases)} cases")
        else:
            print(text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
