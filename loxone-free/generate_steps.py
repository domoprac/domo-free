#!/usr/bin/env python3
"""Loxone-free, Fase 2b (modo B): genera la secuencia guiada de pasos para Loxone Config.

Entrada: especificación domo-spec (YAML o JSON) con 'loxone' en project.targets.
Salida (en la carpeta indicada):
  - steps.md    lista de pasos con casillas, pensada para seguirla en Config
  - steps.yaml  los mismos pasos en formato de datos (para otras herramientas)

Cada paso lleva: qué hacer, dónde, resultado esperado y comprobación. Si la comprobación
falla, la persona sabe exactamente en qué paso se rompió.

Un paso 'verificado' tiene todos los nombres de menú visibles en una captura de Loxone Config.
Los demás son 'por verificar': conviene confirmarlos en la versión de Config que se use.

Uso:
    python loxone-free/generate_steps.py spec/examples/casa-ejemplo.yaml -o out/
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
MAPPING_PATH = ROOT / "mapping.yaml"
VALIDATE_PATH = ROOT.parent / "spec" / "tools" / "validate.py"
TEXT_FIELDS = ("action", "where", "expected", "check", "detail")


class GenerationError(Exception):
    """Error de generación con un mensaje pensado para el usuario."""


class _Strict(dict):
    def __missing__(self, key):
        raise GenerationError(f"Falta el dato '{key}' para completar una plantilla de pasos.")


# ----------------------------------------------------------------------------
# Carga y validación
# ----------------------------------------------------------------------------

def _load_validator():
    spec = importlib.util.spec_from_file_location("domo_validate", VALIDATE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_spec(path: Path) -> dict:
    validator = _load_validator()
    spec = validator.load(path)
    schema = json.loads(validator.SCHEMA_PATH.read_text(encoding="utf-8"))
    problems = list(validator.schema_errors(spec, schema))
    if not problems:
        problems = list(validator.reference_errors(spec))
    if problems:
        raise GenerationError("La especificación no es válida:\n  - " + "\n  - ".join(problems))
    if "loxone" not in spec["project"]["targets"]:
        raise GenerationError("El proyecto no incluye 'loxone' en project.targets.")
    return spec


def load_mapping(path: Path = MAPPING_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------
# Lógica
# ----------------------------------------------------------------------------

def _applies(step: dict, options: dict) -> bool:
    cond = step.get("when")
    if not cond:
        return True
    value = options.get(cond["option"])
    if "present" in cond:
        return (value is not None) == cond["present"]
    if "is" in cond:
        return value == cond["is"]
    if "in" in cond:
        return value in cond["in"]
    return bool(value)


def _endpoints_text(endpoints: list) -> str:
    if not endpoints:
        return "sin definir en la especificación"
    parts = []
    for e in endpoints:
        text = e["role"]
        extra = ", ".join(x for x in (e.get("device"), f"canal {e['channel']}" if e.get("channel") else None) if x)
        if extra:
            text += f" ({extra})"
        parts.append(text)
    return "; ".join(parts)


def _render(template: dict, ctx: dict) -> dict:
    step = {"verified": bool(template.get("verified", False))}
    for field in TEXT_FIELDS:
        if field in template:
            step[field] = template[field].format_map(_Strict(ctx))
    return step


def _function_context(func: dict, room: dict, page: str) -> dict:
    options = func.get("options", {})
    acceptance = func.get("acceptance", [])
    check_text = "; ".join(acceptance) if acceptance else (
        func.get("behavior") or "Comprueba cada entrada y cada salida de la función"
    )
    ctx = {
        "room": room["name"],
        "page": page,
        "func": func["name"],
        "func_id": func["id"],
        "need": func.get("need") or "(sin necesidad indicada)",
        "behavior": func.get("behavior") or "el comportamiento de la especificación",
        "inputs_text": _endpoints_text(func.get("inputs", [])),
        "outputs_text": _endpoints_text(func.get("outputs", [])),
        "check_text": check_text,
    }
    ctx.update({f"opt_{k}": v for k, v in options.items()})
    return ctx


def build_steps(spec: dict, mapping: dict) -> list:
    steps: list = []

    def add(section: str, template: dict, ctx: dict, function=None, options=None):
        if not _applies(template, options or {}):
            return
        step = _render(template, ctx)
        step.update({"id": len(steps) + 1, "section": section, "function": function})
        steps.append(step)

    for tpl in mapping["setup"]:
        add("Preparación", tpl, {})

    rooms = {r["id"]: r for r in spec["rooms"]}
    pages = {r["id"]: f"{i}-{r['name']}" for i, r in enumerate(spec["rooms"], start=1)}
    for room in spec["rooms"]:
        ctx = {"room": room["name"], "page": pages[room["id"]]}
        for tpl in mapping["per_room"]:
            add(f"Estancia: {room['name']}", tpl, ctx)

    for func in spec["functions"]:
        ftype = func["type"]
        if ftype not in mapping["types"]:
            raise GenerationError(f"Tipo de función sin plantilla Loxone: '{ftype}'.")
        room = rooms[func["room"]]
        ctx = _function_context(func, room, pages[room["id"]])
        options = func.get("options", {})
        section = f"Función: {room['name']} · {func['name']}"
        for tpl in mapping["types"][ftype]:
            add(section, tpl, ctx, function=func["id"], options=options)
        add(section, mapping["simulation_check"], ctx, function=func["id"])

    funcs = {f["id"]: f for f in spec["functions"]}
    for scene in spec.get("scenes", []):
        lines = []
        for action in scene["actions"]:
            f = funcs[action["function"]]
            lines.append(f"{rooms[f['room']]['name']} · {f['name']}: {action['value']}")
        ctx = {
            "scene": scene["name"],
            "scene_actions": "\n".join(lines),
        }
        for tpl in mapping["scene"]:
            add(f"Escena: {scene['name']}", tpl, ctx, function=f"scene:{scene['id']}")

    for tpl in mapping["closing"]:
        add("Cierre", tpl, {})

    return steps


# ----------------------------------------------------------------------------
# Salidas
# ----------------------------------------------------------------------------

def to_yaml(spec: dict, steps: list) -> str:
    data = {"project": spec["project"]["name"], "steps": steps}
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100)


def to_markdown(spec: dict, steps: list) -> str:
    verified = sum(1 for s in steps if s["verified"])
    lines = [
        f"# Pasos guiados en Loxone Config: {spec['project']['name']}",
        "",
        f"Total: **{len(steps)}** pasos ({verified} con nombres de menú verificados en una captura de Config, "
        f"{len(steps) - verified} por verificar).",
        "",
        "Trabaja sobre una **copia** del proyecto y prueba siempre en simulación antes de cargar al Miniserver. "
        "Los pasos marcados con ⚠ usan nombres de bloques o menús que conviene confirmar en tu versión de Config.",
        "",
    ]
    current = None
    for s in steps:
        if s["section"] != current:
            current = s["section"]
            if lines and lines[-1] != "":
                lines.append("")
            lines += [f"## {current}", ""]
        mark = "" if s["verified"] else " ⚠"
        lines.append(f"- [ ] **Paso {s['id']}.** {s['action']}{mark}")
        if "detail" in s:
            for row in s["detail"].splitlines():
                lines.append(f"  - {row}")
        lines += [
            f"  - **Dónde:** {s['where']}",
            f"  - **Resultado esperado:** {s['expected']}",
            f"  - **Comprobación:** {s['check']}",
        ]
    lines.append("")
    return "\n".join(lines)


def generate(spec_path: Path, out_dir: Path) -> list:
    spec = load_spec(spec_path)
    steps = build_steps(spec, load_mapping())
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "steps.md").write_text(to_markdown(spec, steps), encoding="utf-8")
    (out_dir / "steps.yaml").write_text(to_yaml(spec, steps), encoding="utf-8")
    return steps


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Genera la secuencia guiada de pasos para Loxone Config.")
    parser.add_argument("spec", type=Path, help="especificación domo-spec (YAML o JSON)")
    parser.add_argument("-o", "--out", type=Path, default=Path("out"), help="carpeta de salida")
    args = parser.parse_args(argv)
    try:
        steps = generate(args.spec, args.out)
    except GenerationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Generados {len(steps)} pasos en {args.out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
