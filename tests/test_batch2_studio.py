"""Automated tests for EraTrace Studio CLI integration, adapters, and GitHub Pages gallery integrity."""

from __future__ import annotations

import json
import os
import subprocess
import sys

from eratrace.engines.adapters import adapter_status, generate_blender_script, generate_manim_script
from eratrace.engines.profiles import validate_engine_mode
from eratrace.engines.studio import STUDIO_ENGINES, list_studio_engines


def test_studio_cli_list_json():
    res = subprocess.run(
        [sys.executable, "-m", "eratrace", "studio", "--list", "--json"],
        capture_output=True, text=True, check=True, shell=False,
    )
    data = json.loads(res.stdout)
    for eng in ("web3d", "web2d", "batch2", "midcentury", "papercut", "documentary", "three3d", "blender", "manim"):
        assert eng in data["engines"], f"Missing studio engine: {eng}"
    assert "availability" in data
    assert "adapters" in data


def test_strict_free_engine_mode_gate():
    ok_free = validate_engine_mode("pure_code")
    assert ok_free["ok"] is True
    assert ok_free["strict_free_blocked"] is False

    blocked = validate_engine_mode("ai_assisted", allow_optional_ai=False)
    assert blocked["ok"] is False
    assert blocked["strict_free_blocked"] is True

    blocked_hybrid = validate_engine_mode("hybrid_code_ai", allow_optional_ai=False)
    assert blocked_hybrid["ok"] is False
    assert blocked_hybrid["strict_free_blocked"] is True


def test_blender_and_manim_script_generators(tmp_path):
    bl_py = str(tmp_path / "scene_bl.py")
    generate_blender_script(bl_py, title="Unit Test Scene", engine="CYCLES", width=640, height=360, fps=12, frames=12, samples=4)
    text_bl = open(bl_py, encoding="utf-8").read()
    assert "bpy.ops.render.render(animation=True)" in text_bl
    assert "BrushedGold" in text_bl

    mn_py = str(tmp_path / "scene_mn.py")
    generate_manim_script(mn_py, title="Wave Test")
    text_mn = open(mn_py, encoding="utf-8").read()
    assert "class EraTraceMathScene(Scene):" in text_mn
    assert "MathTex(" not in text_mn  # Must work with zero LaTeX install

    st = adapter_status()
    assert "blender_installed" in st and "manim_installed" in st


def test_gallery_pages_no_parent_traversal_and_nojekyll():
    assert os.path.exists("docs/.nojekyll"), "docs/.nojekyll required for GitHub Pages static assets"
    html = open("docs/index.html", encoding="utf-8").read()
    assert "../assets/" not in html
    assert "../presets/" not in html
    assert "../THIRD_PARTY_NOTICES" not in html
    assert os.path.exists("docs/gallery/brand/icon.png")
    assert os.path.exists("docs/gallery/data/coverage_matrix.json")


def test_gallery_index_every_entry_has_real_media_files():
    idx_path = "docs/gallery/data/gallery_index.json"
    entries = json.load(open(idx_path, encoding="utf-8"))
    assert len(entries) >= 17
    for e in entries:
        vid = e.get("video", "")
        assert vid, f"Gallery entry {e['id']} is missing video MP4 link!"
        full_vid = os.path.join("docs", vid)
        assert os.path.exists(full_vid) and os.path.getsize(full_vid) > 10_000, f"Missing/tiny video for {e['id']}: {full_vid}"
        for key in ("thumb", "gif", "qa"):
            rel = e.get(key)
            if rel:
                full = os.path.join("docs", rel)
                assert os.path.exists(full), f"Missing {key} for {e['id']}: {full}"
        assert ".." not in vid, f"Parent traversal in video path for {e['id']}: {vid}"
