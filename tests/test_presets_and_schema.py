import json
import os
import jsonschema
from eratrace.presets import PRESETS_DIR, load_catalog, load_original_cast, load_verified_manifest


def test_preset_catalog_honest_counts_and_schema():
    cat = load_catalog()
    schema_path = os.path.join(PRESETS_DIR, "schema.json")
    with open(schema_path, "r", encoding="utf-8") as fh:
        schema = json.load(fh)

    presets = cat["presets"]
    cats = {p["category"] for p in presets}
    assert len(cats) == 19
    assert cat["counts"]["categories"] == 19
    assert cat["counts"]["implemented_executable"] == len(presets)
    assert len(presets) == 57

    verified_manifest = load_verified_manifest().get("verified_presets", {})
    actual_verified = sum(1 for p in presets if p["status"] == "render_verified")
    assert cat["counts"]["render_verified"] == actual_verified
    assert actual_verified == len(verified_manifest)

    for p in presets:
        jsonschema.validate(instance=p, schema=schema)


def test_original_cast_consistency():
    cast = load_original_cast()
    assert {"aarav", "maya", "kabira", "pip", "nova"}.issubset(cast.keys())
    for cid, spec in cast.items():
        assert spec["char_id"] == cid
        assert spec["top"].startswith("#")
        assert spec["outline"].startswith("#")
