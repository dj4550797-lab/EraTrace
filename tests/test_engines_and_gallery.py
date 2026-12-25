import json
import os
from eratrace.engines import (
    ENGINE_MODES,
    RENDER_PROFILES,
    detect_optional_engines,
    generate_blender_script,
    generate_manim_script,
    get_render_profile,
    validate_engine_mode,
)


def test_engine_modes_and_strict_free_gate():
    assert set(ENGINE_MODES) == {"pure_code", "ai_assisted", "hybrid_code_ai"}
    assert validate_engine_mode("pure_code")["ok"] is True
    blocked = validate_engine_mode("ai_assisted", allow_optional_ai=False)
    assert blocked["ok"] is False and blocked["strict_free_blocked"] is True
    assert validate_engine_mode("hybrid_code_ai", allow_optional_ai=True)["ok"] is True


def test_render_profiles_and_engine_probe():
    for name in RENDER_PROFILES:
        prof = get_render_profile(name)
        assert prof.max_width > 0 and prof.default_fps >= 12
    info = detect_optional_engines()
    assert info["cairo_2d"]["free_local"] is True
    assert info["ai_assisted_external"]["free_local"] is False


def test_blender_and_manim_adapters(tmp_path):
    bp = generate_blender_script(str(tmp_path / "scene.py"), title="Test Blender")
    mp = generate_manim_script(str(tmp_path / "math.py"), title="Test Manim")
    assert "import bpy" in open(bp).read()
    assert "from manim import" in open(mp).read()


def test_coverage_matrix_and_gallery_index_integrity():
    m = json.load(open("presets/coverage_matrix.json", encoding="utf-8"))
    assert m["inventory_summary"]["total_researched_entries"] == 267
    assert len(m["families"]) >= 20
    assert os.path.exists("docs/index.html")
    # Ensure no third-party promo/spam URLs leaked into public gallery while preserving legal MIT attribution link
    html = open("docs/index.html", encoding="utf-8").read().lower()
    for bad in ("cyberbara", "vidslab", "superprofile", "github.com/doorlessai", "github.com/lemomo-ai"):
        assert bad not in html
    assert "third_party_notices.md" in html
