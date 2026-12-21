"""Deterministic schema-boundary payload generation."""

from __future__ import annotations

import copy
import random
import string

MAX_GEN_LENGTH = 10_000
MAX_GEN_ITEMS = 1_000
MAX_DEPTH = 16

UNICODE_CASES = [
    "café",
    "naïve",
    "日本語",
    "emoji-🚀",
    "e\u0301_combining",
    "\u202e_rtlo",
    "null\x00byte",
]
MALFORMED_STRINGS = [
    "",
    " ",
    "a" * 10000,
    "<script>alert(1)</script>",
    "../etc/passwd",
    "'; DROP TABLE users; --",
    "\n\r\t",
]


def _valid_value(schema, rng, _depth=0):
    if not isinstance(schema, dict) or _depth >= MAX_DEPTH:
        return None
    kind = schema.get("type")
    if "enum" in schema:
        choices = schema["enum"]
        return rng.choice(choices) if choices else None
    if kind == "string":
        length = min(MAX_GEN_LENGTH, max(1, int(schema.get("minLength", 1))))
        return "".join(rng.choices(string.ascii_letters, k=length))
    if kind == "integer":
        low = int(schema.get("minimum", 0))
        high = int(schema.get("maximum", low + 100))
        if high < low:
            low, high = high, low
        return rng.randint(low, high)
    if kind == "number":
        low = float(schema.get("minimum", 0.0))
        high = float(schema.get("maximum", low + 100.0))
        if high < low:
            low, high = high, low
        return round(rng.uniform(low, high), 3)
    if kind == "boolean":
        return rng.choice([True, False])
    if kind == "array":
        count = min(MAX_GEN_ITEMS, max(0, int(schema.get("minItems", 1))))
        return [_valid_value(schema.get("items", {}), rng, _depth + 1) for _ in range(count)]
    if kind == "object":
        props = schema.get("properties") or {}
        required = schema.get("required") or list(props)
        return {key: _valid_value(props.get(key, {}), rng, _depth + 1) for key in required}
    return None


def boundary_cases(schema):
    cases = []
    if not isinstance(schema, dict):
        return cases
    kind = schema.get("type")
    if kind == "string":
        for length in (
            0,
            1,
            int(schema.get("minLength", 0)),
            int(schema.get("maxLength", 0) or 0),
        ):
            if length >= 0:
                cases.append("a" * min(length, MAX_GEN_LENGTH))
        cases.extend(UNICODE_CASES[:3])
    elif kind in {"integer", "number"}:
        for key in ("minimum", "maximum"):
            if key in schema:
                value = schema[key]
                cases.extend([value, value - 1, value + 1])
        cases.extend([0, -1])
    elif kind == "array":
        for count in (0, 1, int(schema.get("minItems", 0)), int(schema.get("maxItems", 0) or 0)):
            if count >= 0:
                capped = min(count, MAX_GEN_ITEMS)
                cases.append(
                    [_valid_value(schema.get("items", {}), random.Random(1)) for _ in range(capped)]
                )
    elif kind == "object":
        base = _valid_value(schema, random.Random(1))
        cases.append(base)
        for key in list(base):
            broken = copy.deepcopy(base)
            del broken[key]
            cases.append(broken)
        extra = copy.deepcopy(base)
        extra["__unexpected__"] = True
        cases.append(extra)
    elif kind == "boolean":
        cases = [True, False, None, "true", 1]
    return cases


def generate_cases(schema, seed=42, per_field=3):
    rng = random.Random(seed)
    valid = _valid_value(schema, rng)
    cases = [{"name": "valid", "payload": valid, "expected_valid": True}]
    for index, payload in enumerate(boundary_cases(schema)):
        cases.append({"name": f"boundary-{index}", "payload": payload, "expected_valid": None})
    if schema.get("type") == "object":
        props = schema.get("properties") or {}
        for field, prop_schema in props.items():
            for variant in boundary_cases(prop_schema)[: int(per_field)]:
                mutated = copy.deepcopy(valid)
                mutated[field] = variant
                cases.append(
                    {"name": f"{field}-boundary", "payload": mutated, "expected_valid": None}
                )
        for bad in MALFORMED_STRINGS[:3]:
            mutated = copy.deepcopy(valid)
            first_key = next(iter(props), "value")
            mutated[first_key] = bad
            cases.append(
                {"name": f"malformed-{first_key}", "payload": mutated, "expected_valid": None}
            )
    return cases
