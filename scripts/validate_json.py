#!/usr/bin/env python3
"""Minimal JSON Schema validator (no dependencies) for the keywords this repo's schemas use:
type, required, properties, additionalProperties, items, enum, const, minItems, minLength, pattern.
Uses the `jsonschema` package instead when it is installed.

Usage: python3 -I scripts/validate_json.py <schema.json> <data.json> [<data.json> ...]
"""
import json
import re
import sys

TYPES = {
    "object": dict, "array": list, "string": str, "boolean": bool, "null": type(None),
    "integer": int, "number": (int, float),
}


def type_ok(value, t):
    if isinstance(t, list):
        return any(type_ok(value, x) for x in t)
    if t in ("integer", "number") and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[t])


def check(value, schema, path, errors):
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not one of {schema['enum']}")
    if "type" in schema and not type_ok(value, schema["type"]):
        errors.append(f"{path}: expected type {schema['type']}, got {type(value).__name__}")
        return
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: fewer than {schema['minItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                check(item, schema["items"], f"{path}[{i}]", errors)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required '{key}'")
        extra = schema.get("additionalProperties", True)
        for key, sub in value.items():
            if key in props:
                check(sub, props[key], f"{path}.{key}", errors)
            elif extra is False:
                errors.append(f"{path}: unexpected property '{key}'")
            elif isinstance(extra, dict):
                check(sub, extra, f"{path}.{key}", errors)


def validate(data, schema):
    """Return a list of error strings (empty when valid). Prefers the jsonschema package."""
    try:
        import jsonschema  # type: ignore
    except ImportError:
        errs = []
        check(data, schema, "$", errs)
        return errs
    return [f"{'/'.join(map(str, e.path)) or '$'}: {e.message}"
            for e in jsonschema.Draft202012Validator(schema).iter_errors(data)]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    schema = json.load(open(argv[1]))
    failed = False
    for data_path in argv[2:]:
        data = json.load(open(data_path))
        errs = validate(data, schema)
        if errs:
            failed = True
            for e in errs:
                print(f"FAIL  {data_path}: {e}")
        else:
            print(f"OK    {data_path} validates against {argv[1]}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
