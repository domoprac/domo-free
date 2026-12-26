#!/usr/bin/env python3
"""Loxone-free, Fase 2c: diseña la lógica de bloques y su unión con las direcciones KNX.

Loxone Config se programa con bloques y no se maneja desde fuera, así que este programa
no toca Config: muestra cómo montarlo. Para cada función con diseño (hoy, las persianas)
entrega:
  - los objetos KNX a crear en Periferia > Línea KNX/EIB (nombre, espacio, categoría,
    tipo, dirección de grupo, DPT y sentido),
  - los enlaces entre los pines del bloque y esos objetos,
  - un diagrama del esquema (Mermaid),
  - los pasos de montaje y los casos de prueba para la simulación de Config.

Las direcciones de grupo salen de knx-free, así que ETS y Config comparten una sola
fuente de verdad. Cada dato lleva su estado de verificación (blocks.yaml).

Uso:
    python loxone-free/design.py spec/examples/persianas-zennio.yaml -o out/
"""
import argparse
import importlib.util
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
BLOCKS_PATH = ROOT / "blocks.yaml"
KNX_GENERATE_PATH = ROOT.parent / "knx-free" / "generate.py"


class DesignError(Exception):
    """Error de diseño con un mensaje pensado para el usuario."""


class _Strict(dict):
    def __missing__(self, key):
        raise DesignError(f"Falta el dato '{key}' para completar una plantilla.")


# ----------------------------------------------------------------------------
# Carga
# ----------------------------------------------------------------------------

def _load_knx_generate():
    """Carga knx-free/generate.py sin depender del directorio desde el que se ejecute."""
    spec = importlib.util.spec_from_file_location("knx_generate", KNX_GENERATE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["knx_generate"] = module
    spec.loader.exec_module(module)
    return module


def load_blocks(path: Path = BLOCKS_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _up(text: str) -> str:
    """Mayúsculas sin acentos, como en los nombres reales del proyecto (SALON, no SALÓN)."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return plain.upper()


# ----------------------------------------------------------------------------
# Diseño
# ----------------------------------------------------------------------------

def _design_function(func, room, n, gas, tpl, blocks, device):
    block = blocks["blocks"][tpl["block"]]
    base = tpl["name_base"].format_map(_Strict(n=n, room=_up(room["name"]), name=_up(func["name"])))
    pins_in = {p["name"] for p in block["pins"]["inputs"]}
    pins_out = {p["name"] for p in block["pins"]["outputs"]}

    objects, links = [], []
    names = {}
    for obj in tpl["objects"]:
        ga = gas.get((func["id"], obj["key"]))
        if ga is None:
            raise DesignError(f"knx-free no generó el objeto '{obj['key']}' para '{func['id']}'.")
        valid = pins_in if obj["role"] == "sensor" else pins_out
        if obj["pin"] not in valid:
            raise DesignError(f"El pin '{obj['pin']}' no existe en el bloque '{tpl['block']}' con ese sentido.")
        name = f"{base} - {obj['label']}"
        names[obj["key"]] = name
        objects.append({
            "key": obj["key"],
            "name": name,
            "space": room["name"],
            "category": tpl["category"],
            "role": obj["role"],
            "loxone_type": obj["loxone_type"],
            "type_verified": bool(obj["type_verified"]),
            "address": ga.address,
            "dpt": ga.dpt,
        })
        links.append({
            "pin": obj["pin"],
            "direction": "in" if obj["role"] == "sensor" else "out",
            "object": name,
            "address": ga.address,
        })

    warnings = []
    if func.get("options", {}).get("slat_control"):
        warnings.append("El control de lamas aún no tiene diseño en esta fase: se ha ignorado.")

    tests = []
    for t in tpl["tests"]:
        tests.append({"name": t["name"], "do": t["do"].format_map(_Strict(**names)),
                      "expect": t["expect"].format_map(_Strict(**names))})
    for criterion in func.get("acceptance", []):
        tests.append({"name": "Criterio de aceptación", "do": "Compruébalo en la simulación",
                      "expect": criterion})

    dev_text = None
    if func.get("device"):
        dev_text = f"{device['manufacturer']} {device['model']}"
        if func["device"].get("channel"):
            dev_text += f", canal {func['device']['channel']}"

    steps = [
        {"action": f"Crea los {len(objects)} objetos KNX de la tabla, con su dirección y su tipo",
         "where": "Pestaña KNX > Añadir Sensor KNX/EIB y Añadir Actuador KNX/EIB", "verified": True},
        {"action": f"Añade el bloque «{block['title']}» y llámalo «{base}»",
         "where": "Pestaña Bloques de funciones > " + block["category"], "verified": bool(block["title_verified"])},
        {"action": "Enlaza los pines con los objetos según la tabla de enlaces",
         "where": "Página de programa de la estancia", "verified": False},
        {"action": "Conecta las entradas del bloque a tus pulsadores: "
                   + ", ".join(f"{i['pin']} ({i['label'].lower()})" for i in tpl["external_inputs"]),
         "where": "Página de programa de la estancia", "verified": False},
        {"action": f"Asigna el espacio «{room['name']}» y la categoría «{tpl['category']}» a los objetos y al bloque",
         "where": "Propiedades de cada elemento", "verified": False},
        {"action": "Prueba los casos de la tabla antes de cargar nada al Miniserver",
         "where": "Pestaña Simulación", "verified": True},
    ]

    return {
        "function": func["id"], "name": func["name"], "room": room["name"], "device": dev_text,
        "block": {"type": tpl["block"], "title": block["title"], "name": base},
        "external_inputs": tpl["external_inputs"], "objects": objects, "links": links,
        "steps": steps, "tests": tests, "warnings": warnings,
    }


def build_design(spec: dict, blocks: dict, knx) -> dict:
    mapping = knx.load_mapping()
    gas_list, _, _ = knx.build(spec, mapping)
    gas = {(g.function, g.key): g for g in gas_list}
    rooms = {r["id"]: r for r in spec["rooms"]}
    devices = {d["id"]: d for d in spec.get("devices", [])}

    designs, unsupported, counters = [], [], {}
    for func in spec["functions"]:
        tpl = blocks["designs"].get(func["type"])
        if tpl is None:
            unsupported.append({"function": func["id"], "type": func["type"]})
            continue
        counters[func["type"]] = counters.get(func["type"], 0) + 1
        device = devices.get(func.get("device", {}).get("ref"))
        designs.append(_design_function(func, rooms[func["room"]], counters[func["type"]], gas, tpl, blocks, device))
    return {"project": spec["project"]["name"], "designs": designs, "unsupported": unsupported}


def load_spec(path: Path, knx) -> dict:
    spec = knx.load_spec(path)               # valida y exige 'knx' en targets
    if "loxone" not in spec["project"]["targets"]:
        raise DesignError("El proyecto no incluye 'loxone' en project.targets.")
    return spec


# ----------------------------------------------------------------------------
# Salidas
# ----------------------------------------------------------------------------

def to_mermaid(d: dict, idx: int) -> str:
    p = f"f{idx}"
    lines = ["flowchart LR", f'  {p}b["{d["block"]["title"]}<br/>{d["block"]["name"]}"]']
    for i, inp in enumerate(d["external_inputs"]):
        lines.append(f'  {p}i{i}["{inp["label"]}"] -->|{inp["pin"]}| {p}b')
    link_by_name = {link["object"]: link for link in d["links"]}
    for k, obj in enumerate(d["objects"]):
        link = link_by_name[obj["name"]]
        node = f'{p}o{k}["{obj["name"]}<br/>{obj["address"]} · DPT {obj["dpt"]}"]'
        if link["direction"] == "in":
            lines.append(f'  {node} -->|{link["pin"]}| {p}b')
        else:
            lines.append(f'  {p}b -->|{link["pin"]}| {node}')
    return "\n".join(lines)


def to_markdown(result: dict, blocks: dict) -> str:
    designs = result["designs"]
    total = sum(len(d["objects"]) for d in designs)
    lines = [
        f"# Diseño de bloques Loxone: {result['project']}",
        "",
        f"**{len(designs)}** funciones con diseño y **{total}** objetos KNX a crear. "
        "Trabaja sobre una copia del proyecto y prueba siempre en simulación antes de cargar al Miniserver.",
        "",
        "Los datos marcados con ⚠ son supuestos que hay que confirmar en tu Config "
        "(tipos de dato del desplegable, significado de los pines, polaridad).",
        "",
    ]
    for d in designs:
        block = blocks["blocks"][d["block"]["type"]]
        lines += [f"## {d['block']['name']}", ""]
        if d["device"]:
            lines += [f"Actuador: {d['device']}.", ""]
        for w in d["warnings"]:
            lines += [f"> Aviso: {w}", ""]
        lines += ["### Esquema", "", "```mermaid", to_mermaid(d, designs.index(d) + 1), "```", ""]
        lines += ["### Objetos KNX a crear", "",
                  "| Nombre | Espacio | Categoría | Tipo en Config | Dirección | DPT | Sentido |",
                  "|---|---|---|---|---|---|---|"]
        for o in d["objects"]:
            mark = "" if o["type_verified"] else " ⚠"
            sense = "Sensor (entrada)" if o["role"] == "sensor" else "Actuador (salida)"
            lines.append(f"| {o['name']} | {o['space']} | {o['category']} | {o['loxone_type']}{mark} "
                         f"| {o['address']} | {o['dpt']} | {sense} |")
        meaning = {("in", p["name"]): p for p in block["pins"]["inputs"]}
        meaning.update({("out", p["name"]): p for p in block["pins"]["outputs"]})
        lines += ["", "### Enlaces", "", "| Pin del bloque | Sentido | Objeto | Dirección | Significado del pin |",
                  "|---|---|---|---|---|"]
        for link in d["links"]:
            pin = meaning[(link["direction"], link["pin"])]
            mark = "" if pin["verified"] else " ⚠"
            arrow = "bloque → objeto" if link["direction"] == "out" else "objeto → bloque"
            lines.append(f"| {link['pin']} | {arrow} | {link['object']} | {link['address']} | {pin['meaning']}{mark} |")
        for inp in d["external_inputs"]:
            pin = meaning[("in", inp["pin"])]
            mark = "" if pin["verified"] else " ⚠"
            lines.append(f"| {inp['pin']} | entrada → bloque | {inp['label']} (tu entrada) | – | {pin['meaning']}{mark} |")
        lines += ["", "### Pasos de montaje", ""]
        for i, s in enumerate(d["steps"], start=1):
            mark = "" if s["verified"] else " ⚠"
            lines += [f"- [ ] **{i}.** {s['action']}{mark}", f"  - **Dónde:** {s['where']}"]
        lines += ["", "### Casos de prueba en simulación", "", "| # | Qué hacer | Qué esperar |", "|---|---|---|"]
        for i, t in enumerate(d["tests"], start=1):
            lines.append(f"| {i} | {t['do']} | {t['expect']} |")
        lines.append("")
    if result["unsupported"]:
        lines += ["## Funciones sin diseño todavía", ""]
        lines += [f"- `{u['function']}` (tipo `{u['type']}`)" for u in result["unsupported"]]
        lines.append("")
    return "\n".join(lines)


def generate(spec_path: Path, out_dir: Path) -> dict:
    knx = _load_knx_generate()
    blocks = load_blocks()
    try:
        spec = load_spec(spec_path, knx)
        result = build_design(spec, blocks, knx)
    except knx.GenerationError as exc:       # errores de validación o de direccionamiento
        raise DesignError(str(exc)) from exc
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "design.md").write_text(to_markdown(result, blocks), encoding="utf-8")
    (out_dir / "design.yaml").write_text(
        yaml.safe_dump(result, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Diseña los bloques de Loxone y su unión con las direcciones KNX.")
    parser.add_argument("spec", type=Path, help="especificación domo-spec (YAML o JSON)")
    parser.add_argument("-o", "--out", type=Path, default=Path("out"), help="carpeta de salida")
    args = parser.parse_args(argv)
    try:
        result = generate(args.spec, args.out)
    except DesignError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Diseñadas {len(result['designs'])} funciones en {args.out}/ "
          f"({len(result['unsupported'])} sin diseño todavía)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
