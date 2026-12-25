"""Unified EraTrace Visual Catalog & Alias Inventory (267+ Reference Entries + Original Engines + PixelFX).

Separates:
  - Flixora original EraTrace engines (`eratrace/renderer/*`, `eratrace/web/*`, `eratrace/engines/*`)
  - Isolated permissive MIT upstream engines (`engines_upstream/*`) with original licenses preserved

Honesty guarantees:
  - Never reports unrendered engines as `verified_mp4`.
  - Explicitly records excluded trademarked upstream demos (e.g., `living-screencast` / Clawd).
  - Detects and labels overlapping / aliased style IDs.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from typing import Any, Dict, List

UPSTREAM_ROOT = "engines_upstream"
OUT_PATH = "presets/unified_catalog.json"
GALLERY_OUT = "docs/gallery/data/unified_catalog.json"
GALLERY_INDEX = "docs/gallery/data/gallery_index.json"


def _human(slug: str) -> str:
    return " ".join(w.capitalize() for w in slug.replace("_", "-").split("-") if w)


def _find_entry_html(style_dir: str) -> str:
    for root, _, files in os.walk(style_dir):
        if "index.html" in files:
            return os.path.relpath(os.path.join(root, "index.html")).replace("\\", "/")
    for root, _, files in os.walk(style_dir):
        for f in sorted(files):
            if f.endswith((".html", ".js", ".mjs", ".py")):
                return os.path.relpath(os.path.join(root, f)).replace("\\", "/")
    return ""


def _guess_category(slug: str, source: str) -> str:
    s = slug.lower()
    if any(k in s for k in ("horror", "backroom", "noir", "thriller", "dark", "gothic")):
        return "Horror & Suspense"
    if any(k in s for k in ("stick", "dan-koe", "minimal")):
        return "Stickman & Explainer"
    if any(k in s for k in ("anime", "manga", "cel", "comic", "cartoon", "chibi", "ghibli")):
        return "Anime & Cartoon"
    if any(k in s for k in ("map", "globe", "battle", "geo", "atlas", "satellite", "flight", "route")):
        return "Maps & Space"
    if any(k in s for k in ("medical", "anatomy", "bio", "micro", "cell", "dna", "health")):
        return "Medical & Bio"
    if any(k in s for k in ("circuit", "pcb", "teardown", "assembly", "engine", "radar", "blueprint", "lidar", "cad", "mech", "aviation")):
        return "Engineering & Tech"
    if any(k in s for k in ("archive", "briefing", "dossier", "news", "history", "war", "document", "chronicle", "timeline", "ancient")):
        return "Documentary & History"
    if any(k in s for k in ("water", "oil", "ink", "wood", "riso", "ukiyo", "chalk", "crayon", "pencil", "paper", "origami", "felt", "clay")):
        return "Traditional & Tactile"
    if any(k in s for k in ("pixel", "voxel", "ps2", "roblox", "brick", "retro", "crt", "vhs", "ascii", "low-poly", "game")):
        return "Voxel, Pixel & Retro"
    if any(k in s for k in ("chart", "data", "graph", "stat", "finance", "kpi", "math", "manim", "algo")):
        return "Data & Math"
    if any(k in s for k in ("arch", "interior", "product", "studio", "3d", "sims", "diorama", "city")):
        return "3D, Arch & Product"
    return "Motion & Editorial"


def build_unified_catalog() -> Dict[str, Any]:
    entries: List[Dict[str, Any]] = []
    seen_slugs: Dict[str, List[str]] = {}

    def register(item: Dict[str, Any]) -> None:
        slug = item["id"].split(":")[-1].lower()
        seen_slugs.setdefault(slug, []).append(item["id"])
        entries.append(item)

    # Load verified EraTrace rendered MP4 gallery entries
    verified_map: Dict[str, Dict[str, Any]] = {}
    if os.path.exists(GALLERY_INDEX):
        for g in json.load(open(GALLERY_INDEX, encoding="utf-8")):
            verified_map[g["id"]] = g

    native_gallery = {g["native_entry_id"]: g for g in verified_map.values() if g.get("native_entry_id")}

    # 1. EraTrace Original Verified Studio Demos (Flixora MIT)
    for gid, g in verified_map.items():
        if g.get("native_entry_id"):
            continue
        register({
            "id": f"eratrace:{gid}",
            "slug": gid,
            "name": g["name"],
            "source_engine": "eratrace-original",
            "license": "MIT (Flixora)",
            "category": g.get("cat", _guess_category(gid, "eratrace")),
            "engine_mode": g.get("engine_mode", "pure_code"),
            "entry_path": g.get("source", ""),
            "status": "verified_mp4",
            "video": g.get("video", ""),
            "thumb": g.get("thumb", ""),
            "gif": g.get("gif", ""),
            "qa": g.get("qa", ""),
            "res": g.get("res", ""),
            "dur": g.get("dur", ""),
            "prompt": g.get("prompt", ""),
        })

    # 2. Batch 3 Reusable Story-Driven EraTrace Modules (Flixora MIT)
    try:
        from eratrace.renderer.studio_styles import STUDIO_STYLE_REGISTRY
        for sid in sorted(STUDIO_STYLE_REGISTRY.keys()):
            if sid in verified_map:
                continue
            register({
                "id": f"eratrace_b3:{sid}",
                "slug": sid,
                "name": _human(sid),
                "source_engine": "eratrace-batch3-reusable",
                "license": "MIT (Flixora)",
                "category": _guess_category(sid, "eratrace_b3"),
                "engine_mode": "pure_code",
                "entry_path": f"eratrace/renderer/studio_styles.py::{sid}",
                "status": "integrated_ready",
                "video": "",
                "thumb": "",
                "gif": "",
                "qa": "",
                "res": "configurable",
                "dur": "configurable",
                "prompt": f"Create an original narrated multi-scene story using EraTrace's reusable '{sid}' engine with subtitles, camera moves, and phoneme lip-sync.",
            })
    except Exception:
        pass

    # 3. doorlessai/explainer-video (MIT — 132 executable styles)
    ev_dir = os.path.join(UPSTREAM_ROOT, "explainer-video", "styles")
    if os.path.isdir(ev_dir):
        for d in sorted(os.listdir(ev_dir)):
            sd = os.path.join(ev_dir, d)
            if not os.path.isdir(sd):
                continue
            ep = _find_entry_html(sd)
            register({
                "id": f"ev:{d}",
                "slug": d,
                "name": _human(d),
                "source_engine": "explainer-video",
                "license": "MIT (upstream isolated)",
                "category": _guess_category(d, "explainer-video"),
                "engine_mode": "pure_code" if ep.endswith((".html", ".js", ".ts", ".jsx", ".tsx", ".py")) else "hybrid_code_ai",
                "entry_path": ep,
                "status": "source_imported" if ep else "missing_entry",
                "video": "",
                "thumb": "",
                "gif": "",
                "qa": "",
                "res": "upstream-canvas/webgl",
                "dur": "configurable",
                "prompt": f"Render an original EraTrace video using isolated MIT engine 'explainer-video/{d}' with original script, voiceover, and captions.",
            })

    # 4. lemomo-ai/lemo-opuscar (MIT code only — 98 integrated + 1 excluded trademark)
    lo_dir = os.path.join(UPSTREAM_ROOT, "lemo-opuscar", "styles")
    if os.path.isdir(lo_dir):
        for d in sorted(os.listdir(lo_dir)):
            sd = os.path.join(lo_dir, d)
            if not os.path.isdir(sd):
                continue
            ep = _find_entry_html(sd)
            register({
                "id": f"lo:{d}",
                "slug": d,
                "name": _human(d),
                "source_engine": "lemo-opuscar-code",
                "license": "MIT code only (LemoLab, docs excluded)",
                "category": _guess_category(d, "lemo-opuscar"),
                "engine_mode": "pure_code",
                "entry_path": ep,
                "status": "source_imported" if ep else "missing_entry",
                "video": "",
                "thumb": "",
                "gif": "",
                "qa": "",
                "res": "upstream-canvas/webgl",
                "dur": "configurable",
                "prompt": f"Produce an original EraTrace short in style '{d}' via isolated MIT rendering code (zero upstream docs or media reused).",
            })
    register({
        "id": "lo:living-screencast",
        "slug": "living-screencast",
        "name": "Mascot Screencast (Excluded)",
        "source_engine": "lemo-opuscar-code",
        "license": "Excluded (Anthropic Clawd + ThirdPartyMarks)",
        "category": "Excluded / Trademark",
        "engine_mode": "excluded",
        "entry_path": "",
        "status": "excluded_trademark",
        "video": "",
        "thumb": "",
        "gif": "",
        "qa": "",
        "res": "n/a",
        "dur": "n/a",
        "prompt": "Excluded from redistribution to respect third-party mascot and trademark rights.",
    })

    # 5. doorlessai/stickman-video-director (MIT — 20 style references/presets + runtime scripts)
    svd_scripts = os.path.join(UPSTREAM_ROOT, "stickman-video-director", "skills", "directing-stickman-videos")
    if os.path.isdir(svd_scripts):
        for i in range(1, 21):
            tid = f"T{i:02d}"
            register({
                "id": f"svd:{tid}",
                "slug": f"stickman-{tid.lower()}",
                "name": f"Stickman Director Preset {tid}",
                "source_engine": "stickman-video-director",
                "license": "MIT (upstream isolated)",
                "category": "Stickman & Explainer",
                "engine_mode": "pure_code",
                "entry_path": "engines_upstream/stickman-video-director/skills/directing-stickman-videos/scripts/autopilot.mjs",
                "status": "source_imported",
                "video": "",
                "thumb": "",
                "gif": "",
                "qa": "",
                "res": "configurable",
                "dur": "configurable",
                "prompt": f"Direct an original narrated stickman story using preset {tid} and EraTrace's free audio/subtitle pipeline.",
            })

    # 6. artemnovitckii/claude-animation-skills (MIT — 15 style dirs + kit)
    ca_dir = os.path.join(UPSTREAM_ROOT, "claude-animation-skills", "skills")
    if os.path.isdir(ca_dir):
        for d in sorted(os.listdir(ca_dir)):
            sd = os.path.join(ca_dir, d)
            if not os.path.isdir(sd):
                continue
            ep = _find_entry_html(sd)
            register({
                "id": f"ca:{d}",
                "slug": d,
                "name": _human(d),
                "source_engine": "claude-animation-skills",
                "license": "MIT (upstream isolated)",
                "category": _guess_category(d, "claude-animation-skills"),
                "engine_mode": "pure_code",
                "entry_path": ep,
                "status": "source_imported",
                "video": "",
                "thumb": "",
                "gif": "",
                "qa": "",
                "res": "configurable",
                "dur": "configurable",
                "prompt": f"Create an original animated explainer in style '{d}' using isolated MIT kit & EraTrace voice/subtitle pipeline.",
            })

    # 7. Count integrated PixelFX effects (244+ pixel-art FX JS modules under src/fx/)
    pix_dir = os.path.join(UPSTREAM_ROOT, "pixelfx", "src", "fx")
    pix_count = 0
    if os.path.isdir(pix_dir):
        pix_count = sum(1 for _, _, fs in os.walk(pix_dir) for f in fs if f.endswith((".js", ".ts", ".mjs")))

    # Imported files are not equivalent to an executable story adapter.
    from .native_stage import TEMPLATES
    for e in entries:
        if e["id"] in TEMPLATES:
            e["status"] = "native_adapter_ready"
            e["production_mode"] = "spec_template"
        elif e["source_engine"] in ("explainer-video", "lemo-opuscar-code") and e["status"] == "source_imported":
            e["production_mode"] = "author_stage_required"
        g = native_gallery.get(e["id"])
        if g:
            e.update({k: g.get(k, "") for k in ("video", "thumb", "gif", "qa", "res", "dur", "prompt")})
            e["status"] = "verified_mp4"
            e["demo_id"] = g["id"]
            e["demo_origin"] = "original_project_on_native_engine"

    # Detect overlapping aliases across engines
    aliases = {slug: ids for slug, ids in seen_slugs.items() if len(ids) > 1}
    counts_by_source = dict(Counter(e["source_engine"] for e in entries))
    counts_by_status = dict(Counter(e["status"] for e in entries))

    catalog = {
        "schema_version": "3.0.0",
        "brand": "EraTrace by Flixora",
        "summary": {
            "total_catalog_entries": len(entries),
            "by_source": counts_by_source,
            "by_status": counts_by_status,
            "pixelfx_code_effects_integrated": pix_count,
            "alias_overlap_groups": len(aliases),
            "earshot_sfx_integrated": os.path.isdir(os.path.join(UPSTREAM_ROOT, "earshot", "earshot")),
            "animated_shorts_templates_integrated": os.path.isdir(os.path.join(UPSTREAM_ROOT, "claude-animated-shorts", "templates")),
            "code_cartoon_integrated": os.path.isdir(os.path.join(UPSTREAM_ROOT, "code-cartoon-skill", "example")),
        },
        "aliases": aliases,
        "entries": entries,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    os.makedirs(os.path.dirname(GALLERY_OUT), exist_ok=True)
    json.dump(catalog, open(OUT_PATH, "w", encoding="utf-8"), indent=2)
    json.dump(catalog, open(GALLERY_OUT, "w", encoding="utf-8"), indent=2)
    return catalog


if __name__ == "__main__":
    cat = build_unified_catalog()
    print(json.dumps(cat["summary"], indent=2))
