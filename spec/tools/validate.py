#!/usr/bin/env python3
"""Valida una especificación domo-spec (YAML o JSON) contra el esquema.

Además del esquema, comprueba las referencias cruzadas:
- functions[].room debe existir en rooms[].id
- scenes[].actions[].function debe existir en functions[].id
- functions[].device.ref debe existir en devices[].id, y su canal existir y no repetirse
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

    devices = {d["id"]: d for d in spec.get("devices", [])}
    device_ids = [d["id"] for d in spec.get("devices", [])]

    for label, ids in (("rooms", rooms), ("functions", funcs), ("scenes", scenes), ("devices", device_ids)):
        seen = set()
        for i in ids:
            if i in seen:
                yield f"{label}: id repetido '{i}'"
            seen.add(i)

    for f in spec.get("functions", []):
        if f["room"] not in rooms:
            yield f"functions/{f['id']}: la estancia '{f['room']}' no existe"

    used = {}
    for f in spec.get("functions", []):
        dev = f.get("device")
        if not dev:
            continue
        if dev["ref"] not in devices:
            yield f"functions/{f['id']}: el dispositivo '{dev['ref']}' no existe"
            continue
        channel = dev.get("channel")
        total = devices[dev["ref"]].get("channels")
        if channel is not None and total is not None and channel > total:
            yield f"functions/{f['id']}: el canal {channel} no existe en '{dev['ref']}' (tiene {total})"
        if channel is not None:
            key = (dev["ref"], channel)
            if key in used:
                yield f"functions/{f['id']}: el canal {channel} de '{dev['ref']}' ya lo usa '{used[key]}'"
            used[key] = f["id"]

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
