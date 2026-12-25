"""Tests for unified 311+ catalog, isolated MIT upstream adapters, Batch 3 reusable styles & Blender builder."""

from __future__ import annotations

import json
import os

from eratrace.adapters_upstream import find_catalog_entry, render_upstream_html_demo
from eratrace.engines.blender_scenes import SUBJECTS, generate_parameterized_blender_script
from eratrace.presets import load_original_cast
from eratrace.renderer.studio_styles import STUDIO_STYLE_REGISTRY, render_studio_style_frame


def test_unified_catalog_honest_counts_and_license_hygiene():
    cat = json.load(open("presets/unified_catalog.json", encoding="utf-8"))
    s = cat["summary"]
    assert s["total_catalog_entries"] >= 300
    assert s["by_source"]["explainer-video"] == 132
    assert s["by_source"]["lemo-opuscar-code"] == 99
    assert s["by_source"]["stickman-video-director"] == 20
    assert s["by_source"]["claude-animation-skills"] == 15
    assert s["pixelfx_code_effects_integrated"] >= 244
    assert s["earshot_sfx_integrated"] is True

    # Ensure excluded Anthropic Clawd demo is NOT integrated into engines_upstream
    assert not os.path.exists("engines_upstream/lemo-opuscar/styles/living-screencast")
    for root, _, files in os.walk("engines_upstream/lemo-opuscar"):
        for f in files:
            assert not (f.lower().endswith(".md") and f != "NOTICE.md"), f"Disallowed CC-BY-NC doc: {f}"
            assert "clawd" not in f.lower(), f"Disallowed Clawd asset: {f}"


def test_all_16_batch3_reusable_styles_render_custom_stories():
    cast = load_original_cast()
    assert len(STUDIO_STYLE_REGISTRY) == 16
    for sid in STUDIO_STYLE_REGISTRY:
        scene = {
            "title": f"Custom Story: {sid}",
            "card": "TEST CARD",
            "caption": "Dynamic story caption verified",
            "characters": ["aarav", "maya"],
            "speaker": "aarav",
            "dialogue": [{"speaker": "aarav", "text": "Testing dynamic bubble!"}],
            "elements": ["NodeA", "NodeB", "NodeC"],
            "nodes": ["IN", "MID", "OUT"],
            "items": [{"label": "K1", "value": "42", "detail": "sample"}],
            "pins": [{"title": "DOC 1", "date": "2026", "x": 0.3, "y": 0.4}],
            "lines": ["$ echo custom"],
            "setting": "desk",
            "tension": 0.7,
        }
        img = render_studio_style_frame(320, 180, sid, scene, cast, 1.5, 4.0, 12, {"viseme": "AH", "open": 0.6})
        assert img.size == (320, 180)
        assert img.mode == "RGB"


def test_upstream_adapter_rejects_unknown_entry():
    assert find_catalog_entry("does-not-exist-xyz") is None
    res = render_upstream_html_demo("does-not-exist-xyz", "/tmp/x.mp4")
    assert res["ok"] is False


def test_parameterized_blender_builder_all_subjects(tmp_path):
    for subj in SUBJECTS:
        py = str(tmp_path / f"{subj}.py")
        mp4 = str(tmp_path / f"{subj}.mp4")
        generate_parameterized_blender_script(py, mp4, subject=subj, lighting="cyber_neon", camera_move="dolly_in", frames=12, samples=4)
        code = open(py, encoding="utf-8").read()
        assert "scene.cycles.use_denoising = False" in code
        assert f'subject = "{subj}"' in code
        assert "bpy.ops.render.render(animation=True)" in code
