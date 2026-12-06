#!/usr/bin/env python3
"""Valida una especificación domo-spec (YAML o JSON) contra el esquema.

Además del esquema, comprueba las referencias cruzadas:
- functions[].room debe existir en rooms[].id
- scenes[].actions[].function debe existir en functions[].id
- los id no pueden repetirse dentro de su sección

Uso:
    python spec/tools/validate.py spec/examples/casa-ejemplo.yaml
"""
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "project-spec.schema.json"


def load(path: Path):
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    return yaml.safe_load(text)


def schema_errors(spec, schema):
    validator = Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(spec), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in err.absolute_path) or "(raíz)"
        yield f"{where}: {err.message}"


def reference_errors(spec):
    rooms = [r["id"] for r in spec.get("rooms", [])]
    funcs = [f["id"] for f in spec.get("functions", [])]
    scenes = [s["id"] for s in spec.get("scenes", [])]

    for label, ids in (("rooms", rooms), ("functions", funcs), ("scenes", scenes)):
        seen = set()
        for i in ids:
            if i in seen:
                yield f"{label}: id repetido '{i}'"
            seen.add(i)

    for f in spec.get("functions", []):
        if f["room"] not in rooms:
            yield f"functions/{f['id']}: la estancia '{f['room']}' no existe"

    for s in spec.get("scenes", []):
        for a in s.get("actions", []):
            if a["function"] not in funcs:
                yield f"scenes/{s['id']}: la función '{a['function']}' no existe"


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    spec = load(Path(argv[1]))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    problems = list(schema_errors(spec, schema))
    if not problems:  # las referencias solo tienen sentido con estructura válida
        problems = list(reference_errors(spec))
    if problems:
        print("Especificación NO válida:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("Especificación válida.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
