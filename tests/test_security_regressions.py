from sec_schema_fuzzer.core import MAX_GEN_ITEMS, MAX_GEN_LENGTH, boundary_cases, generate_cases


def test_caps_huge_lengths_and_handles_edge_schemas():
    str_cases = boundary_cases({"type": "string", "maxLength": 10**9})
    assert all(len(c) <= MAX_GEN_LENGTH for c in str_cases)
    arr_cases = boundary_cases({"type": "array", "maxItems": 10**6, "items": {"type": "integer"}})
    assert all(len(c) <= MAX_GEN_ITEMS for c in arr_cases)
    assert generate_cases({"type": "string", "enum": []})[0]["payload"] is None
    assert generate_cases({"type": "integer", "minimum": 10, "maximum": 5})[0]["payload"] >= 5
