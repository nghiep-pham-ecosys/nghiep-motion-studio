#!/usr/bin/env python3
"""Check a JSON schema against some rules of the Claude docs page "Structured outputs schema rules" (read 2026-12-24).
Offline: this script knows only the rules listed here. The API itself was not called."""
NUMERIC = ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf")
IGNORED = ("minLength", "maxLength")


def lint(schema, path="record"):
    for key in NUMERIC:
        if key in schema:
            yield f"400     {path}: {key}"
    for key in IGNORED:
        if key in schema:
            yield f"silent  {path}: {key} is not enforced"
    if schema.get("type") == "object":
        if schema.get("additionalProperties") is not False:
            yield f"400     {path}: additionalProperties"
        if not schema.get("properties"):
            yield f"silent  {path}: no keys, only {{}} comes back"
        for name, sub in schema.get("properties", {}).items():
            yield from lint(sub, f"{path}.{name}")
    if "items" in schema:
        yield from lint(schema["items"], f"{path}[]")


def obj(**properties):
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


FIRST = obj(sample={"type": "string", "minLength": 1},
            temperature_K={"type": "number", "exclusiveMinimum": 0},
            uptake=obj())
FIXED = obj(sample={"type": "string"},
            temperature_K={"type": "number", "description": "kelvin, above 0"},
            uptake={"type": "array",
                    "items": obj(gas={"type": "string"}, mmol_g={"type": "number"})})

if __name__ == "__main__":
    for name, schema in (("first try", FIRST), ("fixed", FIXED)):
        problems = list(lint(schema))
        print(f"{name}: {len(problems)} finding(s)")
        for p in problems:
            print("  " + p)
