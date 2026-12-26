"""Tests for EraTrace's 254-style unique Style Directory and --style-name / --find-style CLI."""

from __future__ import annotations

import json
import re
from pathlib import Path

from eratrace.cli import main as cli_main
from eratrace.engines.style_directory import find_styles, load_style_directory, resolve_style_by_name

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_style_directory_uniqueness_and_branding():
    d = load_style_directory()
    styles = d["styles"]
    assert len(styles) == 254
    codes = [s["code"] for s in styles]
    names = [s["display_name"].lower() for s in styles]
    assert len(set(codes)) == len(styles), "Duplicate EraTrace style code found"
    assert len(set(names)) == len(styles), "Duplicate EraTrace style display_name found"

    banned = re.compile(
        r"\b(doorlessai|lemomo|lemolab|artemnovitckii|krisuuu2|kurzgesagt|anthropic|dan[\s-]koe|"
        r"vox|lemmino|fern|hoog|sunnyv2|coldfusion|polymatter|bazbattles|eastory|magnates|"
        r"oversimplified|schooloflife|teded|cgpgrey|kento|amerra|astrum|dayone|github|"
        r"iphone|macbook|nasa|ps2|minecraft|roblox|sims|product[\s-]hunt|lesics|macmave|epichistory)\b",
        re.I,
    )
    for s in styles:
        assert not banned.search(s["display_name"]), f"Unexpected brand term in {s['display_name']}"
        assert s["ai_prompt"] and s["exact_cli"]

    # Gallery copy must stay in sync with presets/style_directory.json
    docs_copy = json.loads((REPO_ROOT / "docs/gallery/data/style_directory.json").read_text(encoding="utf-8"))
    assert docs_copy["summary"] == d["summary"]
    assert (REPO_ROOT / "references/style-directory.md").is_file()


def test_resolve_style_by_name_and_code():
    globe = resolve_style_by_name("Atlantic Data Globe")
    assert globe is not None and globe["code"] == "ET-EX-001" and globe["cli_style"] == "ev:3d-globe-network"

    by_code = resolve_style_by_name("ET-MO-006")
    assert by_code is not None and by_code["display_name"] == "Retro Night City Drive"
    assert by_code["cli_engine"] == "claude_anim"

    cartoon = resolve_style_by_name("Sunset Pixel Balloon")
    assert cartoon is not None and cartoon["cli_engine"] == "code_cartoon" and cartoon["cli_style"] == "pixel"

    stick = resolve_style_by_name("Night Window Stickman")
    assert stick is not None and stick["cli_engine"] == "stickman_native" and stick["cli_style"] == "b10-window"

    hits = find_styles("Horror")
    assert len(hits) >= 1


def test_studio_find_style_and_unknown_name_cli(capsys):
    rc = cli_main(["studio", "--find-style", "Atlantic Data Globe", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["count"] >= 1 and out["matches"][0]["code"] == "ET-EX-001"

    bad_rc = cli_main(["studio", "--style-name", "nonexistent-style-xyz-999", "--out", "/tmp/never.mp4"])
    assert bad_rc == 2
