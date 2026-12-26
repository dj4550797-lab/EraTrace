"""Build EraTrace's canonical unique Style Directory (JSON + Markdown).

Assigns every visual across all 5 built-in EraTrace Studio Suites a unique
EraTrace code and human-readable display name (no duplicates, no third-party
creator/owner/brand names in public display names), mapped straight to the
real native CLI engine command so any compatible AI agent can recognize and
render the exact same visual strictly by name or code.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[1]

# Custom clean EraTrace display names for slugs containing third-party channels/brands or abbreviations
DISPLAY_OVERRIDES: Dict[str, str] = {
    # Explainer Suite (ev:*)
    "ev:3d-globe-network": "Atlantic Data Globe",
    "ev:ai-automation-pipeline": "Neural Pipeline Flow",
    "ev:ai-risk-creature-fable": "Circuit Fable Allegory",
    "ev:algorithm-manim-canvas": "Algorithm Math Board",
    "ev:amerra-medical-3d": "Bio Organ Cutaway 3D",
    "ev:ancient-athens-3d": "Classical Marble Acropolis",
    "ev:ancient-civ-mapboard": "Ancient Realm Mapboard",
    "ev:api-cost-showdown": "Compute Cost Showdown",
    "ev:astrum-space-odyssey": "Deep Space Odyssey",
    "ev:bazbattles-war-parchment": "Chronicle War Parchment",
    "ev:casually-minimal-doodle": "Minimal Ink Doodle",
    "ev:cgpgrey-stick-logic": "Vector Stick Logic",
    "ev:cli-terminal-launch": "Terminal Launch Reel",
    "ev:coldfusion-empire": "Modern Empire Rise",
    "ev:day30-challenge-tracker": "Thirty-Day Progress Arc",
    "ev:dayone-docu-essay": "Opening Chapter Essay",
    "ev:eastory-frontline-map": "Eastern Frontline Map",
    "ev:epichistory-3d-campaign": "Grand Campaign 3D",
    "ev:fern-3d-crime-room": "Noir Evidence Room 3D",
    "ev:founder-mrr-milestone": "Revenue Milestone Arc",
    "ev:github-3d-skyline": "Commit Skyline 3D",
    "ev:globaldata-3d-scale": "Global Data Columns 3D",
    "ev:hoog-3d-monolith": "Studio Monolith 3D",
    "ev:iphone-spatial-reel": "Glass Handset Spatial",
    "ev:kento-bento-blueprint": "Modular Bento Blueprint",
    "ev:kurzgesagt-cosmos": "Bright Vector Cosmos",
    "ev:lemmino-noir-dossier": "Shadow Archive Dossier",
    "ev:lesics-engineering-3d": "Rotor Mechanics 3D",
    "ev:llm-transformer-3d": "Attention Tensor 3D",
    "ev:macbook-3d-showcase": "Laptop Studio Turnaround",
    "ev:macmave-3d-mystery": "Mystery Corridor 3D",
    "ev:magnates-corkboard": "Red-String Corkboard",
    "ev:military-toe-cards": "Order-of-Battle Cards",
    "ev:nasa-cosmos-sim": "Orbital Mission Sim",
    "ev:oversimplified-history-stage": "Comic History Stage",
    "ev:pareto-80-20-lever": "Leverage Balance 80-20",
    "ev:pharma-moa-whiteboard": "Molecular Whiteboard",
    "ev:polymatter-vector-econ": "Vector Macro Economics",
    "ev:product-hunt-teaser": "Launch Day Teaser",
    "ev:realdata-3d-columns": "Bar Horizon Columns 3D",
    "ev:rich-vs-broke-cashflow": "Split Paycheck Cashflow",
    "ev:saas-spatial-tour": "Cloud App Spatial Tour",
    "ev:schooloflife-vintage-collage": "Philosophy Paper Collage",
    "ev:sunnyv2-rise-fall": "Creator Arc Rise-Fall",
    "ev:system-arch-iso": "Isometric System Stack",
    "ev:teded-editorial-cutout": "Editorial Story Cutout",
    "ev:vox-halftone": "Press Halftone Explainer",
    "ev:before-after-ux-slider": "Before-After Lens Wipe",
    # Cinema Suite (lo:*)
    "lo:bauhaus-shapes": "Bauhaus Geometric Motion",
    "lo:art-deco": "Art Deco Gold Cinema",
    "lo:ascii-crt": "Phosphor ASCII Monitor",
    "lo:backrooms": "Liminal Hallway Horror",
    "lo:cel-anime-80s": "Retro Cel Anime 80s",
    "lo:crayon-world": "Pastel Crayon World",
    "lo:crayon-book": "Warm Crayon Storybook",
    "lo:hd-2d": "Diorama Pixel Depth",
    "lo:hologram-hud": "Cyan Hologram Telemetry",
    "lo:ipad-sketch": "Digital Tablet Sketch",
    "lo:iso-infographic": "Isometric Data Diorama",
    "lo:lidar-survey": "LiDAR Point-Cloud Scan",
    "lo:lowpoly-island": "Low-Poly Drift Island",
    "lo:one-bit-dither": "Monochrome Dither Print",
    "lo:papercut-red": "Crimson Paper Relief",
    "lo:pip-simulation": "Picture-in-Picture Sim",
    "lo:pixel-rpg": "Chiptune Pixel Quest",
    "lo:scifi-toon": "Retro Sci-Fi Cartoon",
    "lo:security-xray": "Amber X-Ray Scanner",
    "lo:ukiyoe": "Woodblock Wave Print",
    "lo:dataviz": "Cinema Data Chronicle",
    "lo:microgame": "Arcade Microgame Loop",
    "lo:midcentury-toon": "Midcentury Ink Cartoon",
    # Motion Suite (cas:*)
    "cas:kurzgesagt": "Vector Orbit Explainer",
    "cas:anthropic": "Warm Editorial Horizon",
    "cas:dan-koe": "Monoline Focus Grid",
    "cas:graph": "Kinetic Chart Motion",
    "cas:minimalistic-graphics": "Minimal Shape Rhythm",
    "cas:ps2": "Retro Night City Drive",
    "cas:map-route": "Animated Route Tracer",
    "cas:low-poly": "Faceted Terrain Glide",
    "cas:minecraft": "Blocky Voxel Frontier",
    "cas:breakdown": "Layered Object Breakdown",
    "cas:roblox": "Playroom Avatar Stage",
    "cas:sims": "Cozy Life Sim Room",
    # Cartoon Suite (cc:*)
    "cc:comic": "Comic Halftone Chase",
    "cc:pixel": "Sunset Pixel Balloon",
    "cc:bauhaus": "Poster Form Cartoon",
    "cc:flow": "Kinetic Ribbon Flow",
    "cc:ascii": "Terminal Glyph Cartoon",
    "cc:lowpoly": "Low-Poly Sky Ascent",
    "cc:drawing": "Hand-Sketched Draft Reel",
    "cc:end": "Cartoon Finale Card",
    # Stickman Suite (stickman:*)
    "stickman:showcase_40s": "Stickman Studio Anthology",
    "stickman:b10-window": "Night Window Stickman",
    "stickman:b5-causal-interruption": "Lap Dog Interruption",
    "stickman:b5-mei-event-relay": "Event Relay Stickman",
}

ACRONYMS = {
    "3d": "3D",
    "2d": "2D",
    "ai": "AI",
    "b2b": "B2B",
    "cli": "CLI",
    "crt": "CRT",
    "glsl": "GLSL",
    "hud": "HUD",
    "iso": "Iso",
    "llm": "LLM",
    "mrr": "MRR",
    "qa": "Q&A",
    "rpg": "RPG",
    "ux": "UX",
    "vs": "vs",
}


def _humanize_slug(slug: str, suffix: str = "") -> str:
    parts = re.split(r"[-_]+", slug.strip())
    words = []
    for p in parts:
        pl = p.lower()
        if pl in ACRONYMS:
            words.append(ACRONYMS[pl])
        elif p.isdigit():
            words.append(p)
        else:
            words.append(p.capitalize())
    name = " ".join(words)
    if suffix:
        name = f"{name} {suffix}".strip()
    return name


def _display_name(entry_id: str, slug: str, suite_suffix: str) -> str:
    if entry_id in DISPLAY_OVERRIDES:
        return DISPLAY_OVERRIDES[entry_id]
    return _humanize_slug(slug, suite_suffix)


def main() -> None:
    audit = json.loads((REPO_ROOT / "docs/gallery/data/upstream_230_audit.json").read_text(encoding="utf-8"))
    live_list = json.loads((REPO_ROOT / "docs/gallery/five_repos_all/live_thumbs_index.json").read_text(encoding="utf-8"))
    cas_list = json.loads((REPO_ROOT / "docs/gallery/five_repos_all/cas_index.json").read_text(encoding="utf-8"))
    cc_list = json.loads((REPO_ROOT / "docs/gallery/five_repos_all/cc_index.json").read_text(encoding="utf-8"))
    audit_mp4s = json.loads((REPO_ROOT / "docs/gallery/upstream_demos/audit_videos.json").read_text(encoding="utf-8"))
    showcases_40s = json.loads((REPO_ROOT / "docs/gallery/five_repos_40s/showcase_40s.json").read_text(encoding="utf-8"))

    live_by_id = {x["id"]: x for x in live_list}
    mp4_by_id = {x["entry_id"]: x for x in audit_mp4s if x.get("ok")}

    styles: List[Dict[str, Any]] = []
    used_names: set[str] = set()

    def register(rec: Dict[str, Any]) -> None:
        nm = rec["display_name"]
        if nm.lower() in used_names:
            raise ValueError(f"Duplicate EraTrace display_name detected: {nm} ({rec['id']})")
        used_names.add(nm.lower())
        styles.append(rec)

    # 1. EraTrace Explainer Suite (132)
    for idx, e in enumerate(sorted(audit["explainer-video"], key=lambda r: r["slug"]), start=1):
        slug = e["slug"]
        eid = f"ev:{slug}"
        code = f"ET-EX-{idx:03d}"
        name = _display_name(eid, slug, "")
        # Avoid any accidental collision with Cinema/Motion/Cartoon
        if name.lower() in used_names:
            name = f"{name} (Explainer)"
        live = live_by_id.get(eid)
        mp4 = mp4_by_id.get(eid)
        is_pure = e["class"] == "pure_code_webgl_or_canvas"
        cli = f'python3 -m eratrace studio --style-name "{name}" --duration 30 --width 960 --height 540 --fps 8 --out {slug}.mp4'
        register({
            "code": code,
            "display_name": name,
            "id": eid,
            "slug": slug,
            "suite_key": "explainer-video",
            "suite_name": "EraTrace Explainer Suite",
            "cli_engine": "upstream",
            "cli_style": eid,
            "uses_three": bool(e.get("uses_three")),
            "tech": "Three.js / WebGL 3D" if e.get("uses_three") else "Canvas 2D",
            "compatibility": "pure_code" if is_pure else e["class"],
            "has_live_frame": bool(live),
            "thumb": live["thumb"] if live else None,
            "demo_mp4": mp4["file"].removeprefix("docs/") if mp4 else None,
            "demo_dur": mp4["dur"] if mp4 else None,
            "status": "verified_mp4" if mp4 else ("live_frame" if live else ("pure_code_ready" if is_pure else "asset_note")),
            "exact_cli": cli,
            "ai_prompt": f'Make a 30s video using EraTrace style "{name}" ({code})',
        })

    # 2. EraTrace Cinema Suite (98)
    for idx, e in enumerate(sorted(audit["lemo-opuscar"], key=lambda r: r["slug"]), start=1):
        slug = e["slug"]
        eid = f"lo:{slug}"
        code = f"ET-CN-{idx:03d}"
        name = _display_name(eid, slug, "")
        if name.lower() in used_names:
            name = f"{name} (Cinema)"
        live = live_by_id.get(eid)
        mp4 = mp4_by_id.get(eid)
        is_pure = e["class"] == "pure_code_webgl_or_canvas"
        cli = f'python3 -m eratrace studio --style-name "{name}" --duration 30 --width 960 --height 540 --fps 8 --out {slug}.mp4'
        register({
            "code": code,
            "display_name": name,
            "id": eid,
            "slug": slug,
            "suite_key": "lemo-opuscar",
            "suite_name": "EraTrace Cinema Suite",
            "cli_engine": "upstream",
            "cli_style": eid,
            "uses_three": bool(e.get("uses_three")),
            "tech": "Three.js / WebGL 3D" if e.get("uses_three") else "Canvas 2D",
            "compatibility": "pure_code" if is_pure else e["class"],
            "has_live_frame": bool(live),
            "thumb": live["thumb"] if live else None,
            "demo_mp4": mp4["file"].removeprefix("docs/") if mp4 else None,
            "demo_dur": mp4["dur"] if mp4 else None,
            "status": "verified_mp4" if mp4 else ("live_frame" if live else ("pure_code_ready" if is_pure else "asset_note")),
            "exact_cli": cli,
            "ai_prompt": f'Make a 30s video using EraTrace style "{name}" ({code})',
        })

    # 3. EraTrace Motion Suite (12 verified standalone MP4s)
    for idx, c in enumerate(cas_list, start=1):
        slug = c["slug"]
        eid = c["id"]
        code = f"ET-MO-{idx:03d}"
        name = _display_name(eid, slug, "")
        if name.lower() in used_names:
            name = f"{name} (Motion)"
        cli = f'python3 -m eratrace studio --style-name "{name}" --duration 12 --width 540 --height 960 --fps 8 --out motion_{slug}.mp4'
        register({
            "code": code,
            "display_name": name,
            "id": eid,
            "slug": slug,
            "suite_key": "claude-animation-skills",
            "suite_name": "EraTrace Motion Suite",
            "cli_engine": "claude_anim",
            "cli_style": slug,
            "uses_three": slug in {"ps2", "low-poly", "minecraft", "roblox", "sims"},
            "tech": "Three.js / GSAP" if slug in {"ps2", "low-poly", "minecraft", "roblox", "sims"} else "SVG / GSAP Motion",
            "compatibility": "pure_code",
            "has_live_frame": True,
            "thumb": c["thumb"].removeprefix("docs/"),
            "demo_mp4": c["file"].removeprefix("docs/"),
            "demo_dur": c["dur"],
            "status": "verified_mp4",
            "exact_cli": cli,
            "ai_prompt": f'Make a 9:16 video using EraTrace style "{name}" ({code})',
        })

    # 4. EraTrace Cartoon Suite (8 verified standalone scene MP4s)
    for idx, c in enumerate(cc_list, start=1):
        slug = c["slug"]
        eid = c["id"]
        code = f"ET-CT-{idx:03d}"
        name = _display_name(eid, slug, "")
        if name.lower() in used_names:
            name = f"{name} (Cartoon)"
        cli = f'python3 -m eratrace studio --style-name "{name}" --duration 12 --width 540 --height 960 --fps 6 --out cartoon_{slug}.mp4'
        register({
            "code": code,
            "display_name": name,
            "id": eid,
            "slug": slug,
            "suite_key": "code-cartoon-skill",
            "suite_name": "EraTrace Cartoon Suite",
            "cli_engine": "code_cartoon",
            "cli_style": slug,
            "uses_three": slug in {"lowpoly", "pixel", "flow"},
            "tech": "Three.js / Shader Scene",
            "compatibility": "pure_code",
            "has_live_frame": True,
            "thumb": c["thumb"].removeprefix("docs/"),
            "demo_mp4": c["file"].removeprefix("docs/"),
            "demo_dur": c["dur"],
            "status": "verified_mp4",
            "exact_cli": cli,
            "ai_prompt": f'Make a 9:16 video using EraTrace style "{name}" ({code})',
        })

    # 5. EraTrace Stickman Suite (4 runnable stage targets)
    stickman_specs = [
        ("showcase_40s", "Full 40s 3-stage Stickman anthology", "docs/gallery/five_repos_40s/demo_04_stickman_director_40s.mp4", "40.0s"),
        ("b10-window", "Night street window suspense stage", None, None),
        ("b5-causal-interruption", "Couch comedy timing interruption stage", None, None),
        ("b5-mei-event-relay", "Relay action SVG stickman stage", None, None),
    ]
    for idx, (slug, desc, mp4_p, dur) in enumerate(stickman_specs, start=1):
        eid = f"stickman:{slug}"
        code = f"ET-ST-{idx:03d}"
        name = _display_name(eid, slug, "")
        cli = f'python3 -m eratrace studio --style-name "{name}" --width 960 --height 540 --fps 8 --out stickman_{slug}.mp4'
        register({
            "code": code,
            "display_name": name,
            "id": eid,
            "slug": slug,
            "suite_key": "stickman-video-director",
            "suite_name": "EraTrace Stickman Suite",
            "cli_engine": "stickman_native",
            "cli_style": slug,
            "uses_three": False,
            "tech": "Canvas / SVG Stage",
            "compatibility": "pure_code",
            "has_live_frame": bool(mp4_p),
            "thumb": "gallery/five_repos_40s/demo_04_stickman_director_40s.png" if mp4_p else None,
            "demo_mp4": mp4_p.removeprefix("docs/") if mp4_p else None,
            "demo_dur": dur,
            "status": "verified_mp4" if mp4_p else "pure_code_ready",
            "notes": desc,
            "exact_cli": cli,
            "ai_prompt": f'Make a video using EraTrace style "{name}" ({code})',
        })

    # Verify zero third-party creator/owner names leaked into display_name / ai_prompt
    banned = re.compile(
        r"\b(doorlessai|lemomo|lemolab|artemnovitckii|krisuuu2|kurzgesagt|anthropic|dan[\s-]koe|"
        r"vox|lemmino|fern|hoog|sunnyv2|coldfusion|polymatter|bazbattles|eastory|magnates|"
        r"oversimplified|schooloflife|teded|cgpgrey|kento|amerra|astrum|dayone|github|"
        r"iphone|macbook|nasa|ps2|minecraft|roblox|sims|product[\s-]hunt|lesics|macmave|epichistory)\b",
        re.I,
    )
    leaks = []
    for s in styles:
        if banned.search(s["display_name"]):
            leaks.append((s["code"], s["display_name"]))
    if leaks:
        raise ValueError(f"Brand/creator term found in display_name: {leaks}")

    by_suite: Dict[str, int] = {}
    by_status: Dict[str, int] = {}
    for s in styles:
        by_suite[s["suite_name"]] = by_suite.get(s["suite_name"], 0) + 1
        by_status[s["status"]] = by_status.get(s["status"], 0) + 1
    ev_lo_live = sum(1 for s in styles if s["suite_key"] in ("explainer-video", "lemo-opuscar") and s["has_live_frame"])
    mo_ct_mp4 = sum(1 for s in styles if s["suite_key"] in ("claude-animation-skills", "code-cartoon-skill") and s["demo_mp4"])

    showcase_list = []
    suite_map = {
        "explainer-video": ("EraTrace Explainer Suite", "ET-EX-40S"),
        "lemo-opuscar": ("EraTrace Cinema Suite", "ET-CN-40S"),
        "stickman-video-director": ("EraTrace Stickman Suite", "ET-ST-40S"),
        "claude-animation-skills": ("EraTrace Motion Suite", "ET-MO-40S"),
        "code-cartoon-skill": ("EraTrace Cartoon Suite", "ET-CT-40S"),
    }
    for sh in showcases_40s:
        sn, scode = suite_map[sh["repo"]]
        showcase_list.append({
            "code": scode,
            "display_name": f"{sn} — 40s Showcase",
            "suite_key": sh["repo"],
            "suite_name": sn,
            "file": sh["file"].removeprefix("docs/"),
            "dur": sh["dur"],
            "res": sh["res"],
            "size_bytes": sh["size_bytes"],
        })

    payload = {
        "schema_version": "1.0",
        "brand": "EraTrace by Flixora",
        "summary": {
            "total_unique_named_styles": len(styles),
            "unique_display_names_verified": len(used_names),
            "by_suite": by_suite,
            "by_status": by_status,
            "live_frames_ev_lo": ev_lo_live,
            "standalone_motion_cartoon_mp4s": mo_ct_mp4,
            "suite_40s_showcases": len(showcase_list),
        },
        "suite_40s_showcases": showcase_list,
        "styles": styles,
    }

    presets_out = REPO_ROOT / "presets/style_directory.json"
    docs_out = REPO_ROOT / "docs/gallery/data/style_directory.json"
    md_out = REPO_ROOT / "references/style-directory.md"

    presets_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    docs_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Build clean progressive-disclosure Markdown catalog for ANY AI model!
    lines = [
        "# EraTrace Unique Style Directory (254 Named Visual Styles)",
        "",
        "Every visual across all 5 built-in EraTrace Studio Suites has its own **unique EraTrace Name and Code**.",
        "Any compatible AI agent can recognize a requested visual by its name or code and render the **exact same native visual** in one command:",
        "",
        "```bash",
        'python3 -m eratrace studio --find-style "Atlantic Data Globe"',
        'python3 -m eratrace studio --style-name "Atlantic Data Globe" --duration 30 --out video.mp4',
        'python3 -m eratrace studio --style-name "ET-MO-006" --duration 12 --width 540 --height 960 --fps 8 --out city.mp4',
        "```",
        "",
        f"- **Total Unique Named Styles:** **{len(styles)}** (zero duplicates)",
        f"- **Verified Standalone/Audit MP4s:** **{by_status.get('verified_mp4', 0)}** (`20` Motion/Cartoon + `7` audit + `1` Stickman 40s; plus `4` more 40s suite showcases & `2` master reels `30s`/`50s` = **34** total playable MP4s)",
        f"- **Live-Captured Explainer & Cinema Frames:** **{ev_lo_live}** (`119` Explainer + `41` Cinema)",
        "",
    ]
    for sname in [
        "EraTrace Explainer Suite",
        "EraTrace Cinema Suite",
        "EraTrace Motion Suite",
        "EraTrace Cartoon Suite",
        "EraTrace Stickman Suite",
    ]:
        group = [s for s in styles if s["suite_name"] == sname]
        lines.append(f"## {sname} ({len(group)} styles)")
        lines.append("")
        lines.append("| Code | Unique EraTrace Style Name | Tech | Status | CLI Target |")
        lines.append("| --- | --- | --- | --- | --- |")
        for s in group:
            st_lbl = {
                "verified_mp4": "Verified MP4",
                "live_frame": "Live Frame",
                "pure_code_ready": "Pure-Code Ready",
                "asset_note": s["compatibility"],
            }.get(s["status"], s["status"])
            lines.append(f"| `{s['code']}` | **{s['display_name']}** | {s['tech']} | {st_lbl} | `{s['cli_engine']}` / `{s['cli_style']}` |")
        lines.append("")

    md_out.write_text("\n".join(lines), encoding="utf-8")
    print(f"BUILT {len(styles)} unique EraTrace styles (0 duplicates, 0 creator-name leaks)!")
    print("  by_suite :", by_suite)
    print("  by_status:", by_status)


if __name__ == "__main__":
    main()
