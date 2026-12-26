import copy
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "loxone-free"))

import design  # noqa: E402

PERSIANAS = ROOT / "spec" / "examples" / "persianas-zennio.yaml"
CASA = ROOT / "spec" / "examples" / "casa-ejemplo.yaml"


@pytest.fixture(scope="module")
def knx():
    return design._load_knx_generate()


@pytest.fixture
def blocks():
    return design.load_blocks()


@pytest.fixture
def spec():
    return yaml.safe_load(PERSIANAS.read_text(encoding="utf-8"))


def test_four_blinds_sixteen_objects(spec, blocks, knx):
    result = design.build_design(spec, blocks, knx)
    assert len(result["designs"]) == 4 and result["unsupported"] == []
    assert sum(len(d["objects"]) for d in result["designs"]) == 16


def test_addresses_are_in_main_group_4_and_unique(spec, blocks, knx):
    result = design.build_design(spec, blocks, knx)
    addresses = [o["address"] for d in result["designs"] for o in d["objects"]]
    assert all(a.startswith("4/0/") for a in addresses)
    assert len(addresses) == len(set(addresses))
    first = {o["key"]: o["address"] for o in result["designs"][0]["objects"]}
    assert first == {"move": "4/0/0", "stop": "4/0/1", "position": "4/0/2", "status_position": "4/0/3"}


def test_addresses_match_knx_free(spec, blocks, knx):
    """Una sola fuente de verdad: Loxone usa las mismas direcciones que se importan en ETS."""
    gas, _, _ = knx.build(spec, knx.load_mapping())
    expected = {(g.function, g.key): g.address for g in gas}
    for d in design.build_design(spec, blocks, knx)["designs"]:
        for o in d["objects"]:
            assert expected[(d["function"], o["key"])] == o["address"]


def test_object_names_follow_project_convention(spec, blocks, knx):
    d = design.build_design(spec, blocks, knx)["designs"]
    assert d[0]["block"]["name"] == "PERSIANA 1 SALON VENTANAL SUR-OESTE"
    assert d[0]["objects"][3]["name"] == "PERSIANA 1 SALON VENTANAL SUR-OESTE - ESTADO"
    assert d[2]["block"]["name"] == "PERSIANA 3 ESTUDIO VENTANA"
    assert d[3]["objects"][0]["space"] == "Dormitorio principal"


def test_sensor_goes_to_input_pin_and_actuators_to_output_pins(spec, blocks, knx):
    d = design.build_design(spec, blocks, knx)["designs"][0]
    by_key = {o["key"]: o for o in d["objects"]}
    assert by_key["status_position"]["role"] == "sensor"
    pins = {(link["pin"], link["direction"]) for link in d["links"]}
    assert pins == {("Lo", "out"), ("So", "out"), ("Pos", "out"), ("Pos", "in")}


def test_catalog_pins_exist_for_every_template(blocks):
    for name, tpl in blocks["designs"].items():
        block = blocks["blocks"][tpl["block"]]
        ins = {p["name"] for p in block["pins"]["inputs"]}
        outs = {p["name"] for p in block["pins"]["outputs"]}
        for obj in tpl["objects"]:
            assert obj["pin"] in (ins if obj["role"] == "sensor" else outs), (name, obj["key"])
        for inp in tpl["external_inputs"]:
            assert inp["pin"] in ins


def test_tests_use_real_object_names_and_acceptance(spec, blocks, knx):
    d = design.build_design(spec, blocks, knx)["designs"][0]
    assert any("PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR" in t["expect"] for t in d["tests"])
    assert any(t["name"] == "Criterio de aceptación" and "detiene" in t["expect"] for t in d["tests"])


def test_unverified_data_is_flagged(spec, blocks, knx):
    md = design.to_markdown(design.build_design(spec, blocks, knx), blocks)
    assert "⚠" in md and "```mermaid" in md and "flowchart LR" in md
    # el tipo visto en la captura no lleva aviso
    line = next(row for row in md.splitlines() if "ESTADO |" in row and "Dimmer/Posición" in row)
    assert "⚠" not in line


def test_unsupported_types_are_listed_not_hidden(blocks, knx):
    spec = yaml.safe_load(CASA.read_text(encoding="utf-8"))
    result = design.build_design(spec, blocks, knx)
    assert [d["function"] for d in result["designs"]] == ["salon_persiana"]
    assert {u["type"] for u in result["unsupported"]} == {"light_dimmer", "hvac_zone"}


def test_slat_control_is_warned(spec, blocks, knx):
    spec["functions"][0]["options"]["slat_control"] = True
    d = design.build_design(spec, blocks, knx)["designs"][0]
    assert d["warnings"] and "lamas" in d["warnings"][0]
    assert len(d["objects"]) == 4      # las lamas de knx-free no entran todavía en el diseño


def test_loxone_target_required(tmp_path, spec, knx):
    spec["project"]["targets"] = ["knx"]
    path = tmp_path / "s.yaml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    with pytest.raises(design.DesignError, match="loxone"):
        design.load_spec(path, knx)


def test_end_to_end(tmp_path):
    result = design.generate(PERSIANAS, tmp_path)
    assert len(result["designs"]) == 4
    assert (tmp_path / "design.md").stat().st_size > 0
    data = yaml.safe_load((tmp_path / "design.yaml").read_text(encoding="utf-8"))
    assert len(data["designs"]) == 4
