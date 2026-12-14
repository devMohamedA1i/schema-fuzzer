# sec-schema-fuzzer

Deterministic payload generator emitting boundary, Unicode, and malformed JSON Schema cases with fixed seeds.
Built with Python for application security and software supply-chain safety, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Fuzzers that are not reproducible cannot guard regressions. This generator always emits the same valid, boundary, structural, Unicode, and injection-shaped cases for a schema and seed.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate cases:

```bash
sec-schema-fuzzer --schema schema.json --seed 42 --output cases.json
```

3. Python API:

```python
from sec_schema_fuzzer import generate_cases

cases = generate_cases(schema, seed=42)
```

## Architecture

A seeded RNG builds one valid exemplar. Boundary cases derive from min/max/length/item constraints; objects also emit missing-field and unexpected-field mutations plus malformed strings (Unicode, control bytes, traversal/injection shapes).

## Usage

CLI flags: `--schema PATH`, `--seed`, `--per-field`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
