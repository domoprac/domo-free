import copy
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "spec" / "tools"))

import validate  # noqa: E402

SCHEMA = json.loads((ROOT / "spec" / "schema" / "project-spec.schema.json").read_text(encoding="utf-8"))
CASA = yaml.safe_load((ROOT / "spec" / "examples" / "casa-ejemplo.yaml").read_text(encoding="utf-8"))
PERSIANAS = yaml.safe_load((ROOT / "spec" / "examples" / "persianas-zennio.yaml").read_text(encoding="utf-8"))


def problems(spec):
    found = list(validate.schema_errors(spec, SCHEMA))
    return found or list(validate.reference_errors(spec))


def test_examples_are_valid():
    assert problems(CASA) == []
    assert problems(PERSIANAS) == []


def test_spec_version_0_1_and_0_2_accepted_but_not_others():
    spec = copy.deepcopy(CASA)
    spec["spec_version"] = "0.2"
    assert problems(spec) == []
    spec["spec_version"] = "0.3"
    assert problems(spec)


def test_unknown_device_reference():
    spec = copy.deepcopy(PERSIANAS)
    spec["functions"][0]["device"]["ref"] = "no_existe"
    assert any("no existe" in p for p in problems(spec))


def test_channel_beyond_device_capacity():
    spec = copy.deepcopy(PERSIANAS)
    spec["functions"][0]["device"]["channel"] = 5
    assert any("canal 5" in p for p in problems(spec))


def test_channel_used_twice():
    spec = copy.deepcopy(PERSIANAS)
    spec["functions"][1]["device"]["channel"] = 1
    assert any("ya lo usa" in p for p in problems(spec))


def test_duplicate_device_ids():
    spec = copy.deepcopy(PERSIANAS)
    spec["devices"].append(copy.deepcopy(spec["devices"][0]))
    assert any("devices: id repetido" in p for p in problems(spec))


def test_device_requires_manufacturer_and_model():
    spec = copy.deepcopy(PERSIANAS)
    del spec["devices"][0]["model"]
    assert problems(spec)
