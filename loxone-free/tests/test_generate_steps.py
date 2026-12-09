import copy
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "loxone-free"))

import generate_steps as gs  # noqa: E402

EXAMPLE = ROOT / "spec" / "examples" / "casa-ejemplo.yaml"


@pytest.fixture
def spec():
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


@pytest.fixture
def mapping():
    return gs.load_mapping()


def test_ids_are_sequential_and_complete(spec, mapping):
    steps = gs.build_steps(spec, mapping)
    assert [s["id"] for s in steps] == list(range(1, len(steps) + 1))
    for s in steps:
        for field in ("section", "action", "where", "expected", "check", "verified"):
            assert field in s and s[field] not in (None, ""), (s["id"], field)


def test_no_unresolved_placeholders(spec, mapping):
    for s in gs.build_steps(spec, mapping):
        for field in gs.TEXT_FIELDS:
            assert "{" not in s.get(field, "") and "}" not in s.get(field, ""), (s["id"], field)


def test_page_names_follow_room_order(spec, mapping):
    text = " ".join(s["action"] for s in gs.build_steps(spec, mapping))
    assert "«1-Salón»" in text and "«2-Dormitorio principal»" in text


def test_every_function_has_a_simulation_check(spec, mapping):
    steps = gs.build_steps(spec, mapping)
    for func in spec["functions"]:
        sims = [s for s in steps if s["function"] == func["id"] and s["where"] == "Pestaña Simulación"]
        assert len(sims) == 1, func["id"]


def test_conditional_steps(spec, mapping):
    def actions():
        return [s["action"] for s in gs.build_steps(spec, mapping)]

    assert not any("lamas" in a for a in actions())
    spec["functions"][1]["options"]["slat_control"] = True
    assert any("lamas" in a for a in actions())

    del spec["functions"][0]["options"]["min_level_pct"]
    assert not any("nivel mínimo" in a for a in actions())


def test_travel_time_and_setpoint_are_used(spec, mapping):
    text = " ".join(s["action"] for s in gs.build_steps(spec, mapping))
    assert "38 s" in text and "19 °C" in text


def test_scene_lists_actions(spec, mapping):
    steps = gs.build_steps(spec, mapping)
    scene = next(s for s in steps if s["function"] == "scene:ver_tele")
    assert "Salón · Luz de techo: 20" in scene["detail"]
    assert "Salón · Persiana ventanal: 100" in scene["detail"]


def test_verified_flag_counts(spec, mapping):
    steps = gs.build_steps(spec, mapping)
    assert any(s["verified"] for s in steps) and any(not s["verified"] for s in steps)
    # el paso de la copia de seguridad usa un menú visto en captura
    assert steps[0]["verified"] is True


def test_all_spec_types_have_templates(mapping):
    schema = yaml.safe_load((ROOT / "spec" / "schema" / "project-spec.schema.json").read_text(encoding="utf-8"))
    types = schema["$defs"]["function"]["properties"]["type"]["enum"]
    assert set(types) <= set(mapping["types"])


def test_loxone_target_required(tmp_path, spec):
    spec["project"]["targets"] = ["knx"]
    path = tmp_path / "spec.yaml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    with pytest.raises(gs.GenerationError, match="loxone"):
        gs.load_spec(path)


def test_end_to_end(tmp_path):
    steps = gs.generate(EXAMPLE, tmp_path)
    md = (tmp_path / "steps.md").read_text(encoding="utf-8")
    assert md.count("- [ ] **Paso") == len(steps)
    assert "\n\n## Estancia: Salón" in md
    data = yaml.safe_load((tmp_path / "steps.yaml").read_text(encoding="utf-8"))
    assert len(data["steps"]) == len(steps)
