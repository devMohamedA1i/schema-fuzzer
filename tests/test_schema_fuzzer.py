import json

from sec_schema_fuzzer import boundary_cases, generate_cases
from sec_schema_fuzzer.cli import main

SCHEMA = {
    "type": "object",
    "required": ["name", "age"],
    "properties": {
        "name": {"type": "string", "minLength": 2, "maxLength": 5},
        "age": {"type": "integer", "minimum": 0, "maximum": 120},
    },
}


def test_deterministic():
    first = generate_cases(SCHEMA, seed=7)
    second = generate_cases(SCHEMA, seed=7)
    assert first == second
    assert first[0]["name"] == "valid"


def test_boundaries():
    values = boundary_cases({"type": "integer", "minimum": 0, "maximum": 10})
    assert -1 in values and 11 in values
    cases = generate_cases(SCHEMA)
    payloads = [c["payload"] for c in cases]
    assert any(isinstance(p, dict) and "age" not in p for p in payloads)


def test_cli(tmp_path, capsys):
    schema = tmp_path / "schema.json"
    schema.write_text(json.dumps(SCHEMA))
    assert main(["--schema", str(schema), "--seed", "1"]) == 0
    assert '"boundary-' in capsys.readouterr().out
