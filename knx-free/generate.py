#!/usr/bin/env python3
"""KNX-free, Fase 2: genera direcciones de grupo para ETS desde una especificación.

Entrada: especificación domo-spec (YAML o JSON) con 'knx' en project.targets.
Salida (en la carpeta indicada):
  - group_addresses.xml  formato XML de exportación/importación de ETS (ga-export/01)
  - group_addresses.csv  formato CSV de ETS (alternativa)
  - objects.md           tabla revisable: dirección, nombre, DPT, función y necesidad

Reglas de direccionamiento (3 niveles):
  - Grupo principal: categoría de la función (iluminación, persianas...), ver mapping.yaml
  - Grupo medio: planta de la estancia (máximo 8 plantas distintas)
  - Subgrupo: contador por (principal, medio), de 0 a 255 (en 0/0 empieza en 1: 0/0/0 está reservada)
  Se puede forzar con x-knx.main_group / x-knx.middle_group en cada función.

Uso:
    python knx-free/generate.py spec/examples/casa-ejemplo.yaml -o out/
"""
import argparse
import csv
import importlib.util
import io
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
MAPPING_PATH = ROOT / "mapping.yaml"
VALIDATE_PATH = ROOT.parent / "spec" / "tools" / "validate.py"
GA_NS = "http://knx.org/xml/ga-export/01"
MAX_MIDDLE = 8      # grupos medios 0-7 en estilo de 3 niveles
MAX_SUB = 256       # subgrupos 0-255
MAX_MAIN = 32       # grupos principales 0-31
MIN_RANGE = 1       # ETS no admite rangos que empiecen en 0 (la dirección 0/0/0 está reservada)


class GenerationError(Exception):
    """Error de generación con un mensaje pensado para el usuario."""


@dataclass
class GA:
    main: int
    middle: int
    sub: int
    name: str
    dpt: str
    function: str
    need: str
    scene_number: int | None = None
    key: str = ""            # clave del objeto en mapping.yaml (move, stop, position...)

    @property
    def address(self) -> str:
        return f"{self.main}/{self.middle}/{self.sub}"


# ----------------------------------------------------------------------------
# Carga y validación
# ----------------------------------------------------------------------------

def _load_validator():
    spec = importlib.util.spec_from_file_location("domo_validate", VALIDATE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_spec(path: Path) -> dict:
    """Carga la especificación y la valida (esquema + referencias)."""
    import json

    validator = _load_validator()
    spec = validator.load(path)
    schema = json.loads(validator.SCHEMA_PATH.read_text(encoding="utf-8"))
    problems = list(validator.schema_errors(spec, schema))
    if not problems:
        problems = list(validator.reference_errors(spec))
    if problems:
        raise GenerationError("La especificación no es válida:\n  - " + "\n  - ".join(problems))
    if "knx" not in spec["project"]["targets"]:
        raise GenerationError("El proyecto no incluye 'knx' en project.targets.")
    return spec


def load_mapping(path: Path = MAPPING_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------
# Lógica
# ----------------------------------------------------------------------------

def dpt_to_ets(dpt: str) -> str:
    """'1.001' -> 'DPST-1-1', '232.600' -> 'DPST-232-600' (formato de ETS)."""
    main, sub = dpt.split(".")
    return f"DPST-{int(main)}-{int(sub)}"


def _applies(obj: dict, options: dict) -> bool:
    cond = obj.get("when")
    if not cond:
        return True
    value = options.get(cond["option"])
    if "is" in cond:
        return value == cond["is"]
    if "in" in cond:
        return value in cond["in"]
    return bool(value)


def _floor_index(rooms: list) -> dict:
    floors = []
    for room in rooms:
        floor = room.get("floor") or "General"
        if floor not in floors:
            floors.append(floor)
    if len(floors) > MAX_MIDDLE:
        raise GenerationError(
            f"Hay {len(floors)} plantas distintas y el estilo de 3 niveles admite {MAX_MIDDLE} "
            "grupos medios. Agrupa estancias en menos plantas o fija x-knx.middle_group."
        )
    return {floor: i for i, floor in enumerate(floors)}


def build(spec: dict, mapping: dict):
    """Devuelve (gas, nombres_principales, nombres_medios)."""
    rooms = {r["id"]: r for r in spec["rooms"]}
    floors = _floor_index(spec["rooms"])
    project_names = {
        int(k): v for k, v in spec["project"].get("knx", {}).get("main_groups", {}).items()
    }
    categories = mapping["categories"]

    counters: dict = {}
    gas: list = []
    main_names: dict = {}
    middle_names: dict = {}

    def next_sub(main: int, middle: int, label: str) -> int:
        # 0/0/0 está reservada en KNX (ETS la rechaza): en el grupo 0/0 se empieza en 1.
        first = 1 if (main, middle) == (0, 0) else 0
        sub = counters.get((main, middle), first)
        if sub >= MAX_SUB:
            raise GenerationError(
                f"El grupo {main}/{middle} supera {MAX_SUB} subgrupos al añadir '{label}'. "
                "Reparte las funciones con x-knx.main_group o x-knx.middle_group."
            )
        counters[(main, middle)] = sub + 1
        return sub

    def register_names(category: str, main: int, middle: int, middle_name: str):
        if not 0 <= main < MAX_MAIN:
            raise GenerationError(f"Grupo principal {main} fuera de rango (0-{MAX_MAIN - 1}).")
        main_names.setdefault(main, project_names.get(main, categories[category]["name"]))
        middle_names.setdefault((main, middle), middle_name)

    for func in spec["functions"]:
        ftype = func["type"]
        if ftype not in mapping["types"]:
            raise GenerationError(f"Tipo de función sin mapeo KNX: '{ftype}'.")
        tmap = mapping["types"][ftype]
        category = tmap["category"]
        override = func.get("x-knx", {})
        room = rooms[func["room"]]
        floor = room.get("floor") or "General"

        main = override.get("main_group", categories[category]["main"])
        if "middle_group" in override:
            middle = override["middle_group"]
            middle_name = f"Grupo medio {middle}"
        else:
            middle = floors[floor]
            middle_name = floor
        register_names(category, main, middle, middle_name)

        options = func.get("options", {})
        for obj in tmap["objects"]:
            if not _applies(obj, options):
                continue
            dpt = override.get("dpt", {}).get(obj["key"], obj["dpt"])
            gas.append(
                GA(
                    main=main,
                    middle=middle,
                    sub=next_sub(main, middle, func["id"]),
                    name=f"{room['name']} {func['name']} - {obj['label']}",
                    dpt=dpt,
                    function=func["id"],
                    need=func.get("need", ""),
                    key=obj["key"],
                )
            )

    scenes = spec.get("scenes", [])
    if len(scenes) > mapping["scene"]["max_scenes"]:
        raise GenerationError(
            f"Hay {len(scenes)} escenas y KNX admite {mapping['scene']['max_scenes']} números de escena."
        )
    if scenes:
        category = mapping["scene"]["category"]
        main = categories[category]["main"]
        register_names(category, main, 0, "General")
        for number, scene in enumerate(scenes, start=1):
            gas.append(
                GA(
                    main=main,
                    middle=0,
                    sub=next_sub(main, 0, scene["id"]),
                    name=f"Escena {scene['name']}",
                    dpt=mapping["scene"]["dpt"],
                    function=f"scene:{scene['id']}",
                    need=scene.get("need", ""),
                    scene_number=number,
                    key="scene",
                )
            )

    return gas, main_names, middle_names


# ----------------------------------------------------------------------------
# Salidas
# ----------------------------------------------------------------------------

def to_xml(gas, main_names, middle_names) -> bytes:
    root = ET.Element("GroupAddress-Export", {"xmlns": GA_NS})
    for main in sorted({g.main for g in gas}):
        start = main * 2048
        main_el = ET.SubElement(
            root, "GroupRange", Name=main_names[main],
            RangeStart=str(max(start, MIN_RANGE)), RangeEnd=str(start + 2047),
        )
        for middle in sorted({g.middle for g in gas if g.main == main}):
            mstart = start + middle * 256
            mid_el = ET.SubElement(
                main_el,
                "GroupRange",
                Name=middle_names[(main, middle)],
                RangeStart=str(max(mstart, MIN_RANGE)),
                RangeEnd=str(mstart + 255),
            )
            for ga in sorted((g for g in gas if g.main == main and g.middle == middle), key=lambda g: g.sub):
                ET.SubElement(
                    mid_el,
                    "GroupAddress",
                    Name=ga.name,
                    Address=ga.address,
                    Description=ga.function,
                    DPTs=dpt_to_ets(ga.dpt),
                )
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def to_csv(gas, main_names, middle_names) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    writer.writerow(
        ["Main", "Middle", "Sub", "Main", "Middle", "Sub",
         "Central", "Unfiltered", "Description", "DatapointType", "Security"]
    )
    for main in sorted({g.main for g in gas}):
        writer.writerow([main_names[main], "", "", str(main), "", "", "", "", "", "", ""])
        for middle in sorted({g.middle for g in gas if g.main == main}):
            writer.writerow(["", middle_names[(main, middle)], "", str(main), str(middle), "", "", "", "", "", ""])
            for ga in sorted((g for g in gas if g.main == main and g.middle == middle), key=lambda g: g.sub):
                writer.writerow(
                    ["", "", ga.name, str(main), str(middle), str(ga.sub),
                     "", "", ga.function, dpt_to_ets(ga.dpt), "Auto"]
                )
    return buffer.getvalue()


def to_markdown(spec: dict, gas) -> str:
    lines = [
        f"# Direcciones de grupo: {spec['project']['name']}",
        "",
        f"Total: **{len(gas)}** direcciones de grupo. Revisar antes de importar en ETS.",
        "",
        "| Dirección | Nombre | DPT | Función | Nº escena | Necesidad |",
        "|---|---|---|---|---|---|",
    ]
    for ga in sorted(gas, key=lambda g: (g.main, g.middle, g.sub)):
        need = ga.need.replace("|", "\\|")
        number = ga.scene_number if ga.scene_number is not None else ""
        lines.append(f"| {ga.address} | {ga.name} | {ga.dpt} | {ga.function} | {number} | {need} |")
    lines.append("")
    return "\n".join(lines)


def generate(spec_path: Path, out_dir: Path) -> list:
    spec = load_spec(spec_path)
    gas, main_names, middle_names = build(spec, load_mapping())
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "group_addresses.xml").write_bytes(to_xml(gas, main_names, middle_names))
    (out_dir / "group_addresses.csv").write_text(to_csv(gas, main_names, middle_names), encoding="utf-8")
    (out_dir / "objects.md").write_text(to_markdown(spec, gas), encoding="utf-8")
    return gas


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Genera direcciones de grupo KNX para ETS.")
    parser.add_argument("spec", type=Path, help="especificación domo-spec (YAML o JSON)")
    parser.add_argument("-o", "--out", type=Path, default=Path("out"), help="carpeta de salida")
    args = parser.parse_args(argv)
    try:
        gas = generate(args.spec, args.out)
    except GenerationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Generadas {len(gas)} direcciones de grupo en {args.out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
