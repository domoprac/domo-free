import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "knx-free"))

import generate  # noqa: E402

EXAMPLE = ROOT / "spec" / "examples" / "casa-ejemplo.yaml"
NS = {"ga": generate.GA_NS}


@pytest.fixture
def spec():
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


@pytest.fixture
def mapping():
    return generate.load_mapping()


def test_dpt_to_ets():
    assert generate.dpt_to_ets("1.001") == "DPST-1-1"
    assert generate.dpt_to_ets("9.001") == "DPST-9-1"
    assert generate.dpt_to_ets("232.600") == "DPST-232-600"


def test_example_counts_and_addresses(spec, mapping):
    gas, main_names, middle_names = generate.build(spec, mapping)
    # regulador 5 + persiana 4 (sin lamas) + clima 4 (calefacción) + 1 escena
    assert len(gas) == 14
    addresses = [g.address for g in gas]
    assert len(addresses) == len(set(addresses)), "direcciones duplicadas"
    assert addresses[0] == "0/0/1"                      # 0/0/0 está reservada en KNX
    assert "2/1/0" in addresses                         # dormitorio, planta alta
    assert main_names[0] == "Iluminación"               # nombre tomado de la especificación
    assert main_names[7] == "Escenas"                   # nombre por defecto
    assert middle_names[(0, 0)] == "Planta baja"


def test_conditional_objects(spec, mapping):
    spec["functions"][1]["options"]["slat_control"] = True
    gas, _, _ = generate.build(spec, mapping)
    names = [g.name for g in gas if g.function == "salon_persiana"]
    assert any("lamas" in n for n in names)
    assert len(names) == 6

    spec["functions"][2]["options"]["mode"] = "both"
    gas, _, _ = generate.build(spec, mapping)
    names = [g.name for g in gas if g.function == "dormitorio1_clima"]
    assert any("calefacción" in n for n in names) and any("refrigeración" in n for n in names)


def test_dpt_override(spec, mapping):
    spec["functions"][0]["x-knx"] = {"dpt": {"value": "5.010"}}
    gas, _, _ = generate.build(spec, mapping)
    value = next(g for g in gas if g.function == "salon_luz_techo" and "Valor de brillo" in g.name)
    assert value.dpt == "5.010"


def test_xml_structure_and_ranges(spec, mapping):
    gas, main_names, middle_names = generate.build(spec, mapping)
    root = ET.fromstring(generate.to_xml(gas, main_names, middle_names))
    assert root.tag == f"{{{generate.GA_NS}}}GroupAddress-Export"

    for main_el in root.findall("ga:GroupRange", NS):
        start, end = int(main_el.get("RangeStart")), int(main_el.get("RangeEnd"))
        assert start >= 1, "ETS rechaza rangos que empiezan en 0"
        assert end % 2048 == 2047
        for mid_el in main_el.findall("ga:GroupRange", NS):
            mstart, mend = int(mid_el.get("RangeStart")), int(mid_el.get("RangeEnd"))
            assert mstart >= 1 and start <= mstart and mend <= end and mend % 256 == 255
            for ga in mid_el.findall("ga:GroupAddress", NS):
                main, middle, sub = (int(x) for x in ga.get("Address").split("/"))
                raw = main * 2048 + middle * 256 + sub
                assert mstart <= raw <= mend
                assert ga.get("DPTs").startswith("DPST-")

    assert len(root.findall(".//ga:GroupAddress", NS)) == len(gas)


def test_csv_shape(spec, mapping):
    gas, main_names, middle_names = generate.build(spec, mapping)
    lines = generate.to_csv(gas, main_names, middle_names).strip().split("\r\n")
    assert lines[0].startswith('"Main";"Middle";"Sub"')
    assert all(line.count(";") == 10 for line in lines)   # 11 columnas
    assert len(lines) == 1 + 4 + 4 + len(gas)             # cabecera + principales + medios + GA


def test_too_many_floors(spec, mapping):
    spec = copy.deepcopy(spec)
    spec["rooms"] = [{"id": f"r{i}", "name": f"R{i}", "floor": f"P{i}"} for i in range(9)]
    spec["functions"] = [{"id": "f1", "room": "r0", "type": "generic_switch", "name": "X"}]
    spec["scenes"] = []
    with pytest.raises(generate.GenerationError, match="plantas"):
        generate.build(spec, mapping)


def test_subgroup_overflow(spec, mapping):
    spec = copy.deepcopy(spec)
    spec["functions"] = [
        {"id": f"f{i}", "room": "salon", "type": "light_dimmer", "name": f"L{i}"} for i in range(52)
    ]
    spec["scenes"] = []
    with pytest.raises(generate.GenerationError, match="256"):
        generate.build(spec, mapping)


def test_knx_target_required(tmp_path, spec):
    spec["project"]["targets"] = ["loxone"]
    path = tmp_path / "spec.yaml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    with pytest.raises(generate.GenerationError, match="knx"):
        generate.load_spec(path)


def test_end_to_end(tmp_path):
    gas = generate.generate(EXAMPLE, tmp_path)
    assert len(gas) == 14
    for name in ("group_addresses.xml", "group_addresses.csv", "objects.md"):
        assert (tmp_path / name).stat().st_size > 0


def test_reserved_address_never_used(spec, mapping):
    gas, main_names, middle_names = generate.build(spec, mapping)
    assert all(g.address != "0/0/0" for g in gas)
    csv_text = generate.to_csv(gas, main_names, middle_names)
    assert '"0";"0";"0"' not in csv_text
    root = ET.fromstring(generate.to_xml(gas, main_names, middle_names))
    assert all(ga.get("Address") != "0/0/0" for ga in root.iter(f"{{{generate.GA_NS}}}GroupAddress"))


def test_every_address_remembers_its_object_key(spec, mapping):
    gas, _, _ = generate.build(spec, mapping)
    assert all(g.key for g in gas)
    blinds = {g.key for g in gas if g.function == "salon_persiana"}
    assert blinds == {"move", "stop", "position", "status_position"}
    assert [g.key for g in gas if g.function.startswith("scene:")] == ["scene"]
