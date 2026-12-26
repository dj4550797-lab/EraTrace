"""Unified command-line interface for EraTrace (by Flixora)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List

from PIL import Image, ImageDraw

from . import __version__
from .audio import save_sfx_wav
from .brand import generate_brand_assets
from .capabilities import detect_capabilities
from .channel import ChannelProfile, TopicHistory, audit_channel, build_topic_menu
from .director import estimate_render_budget, scaffold_project, validate_project
from .engines.adapters import adapter_status
from .engines.studio import STUDIO_ENGINES, list_studio_engines, list_upstream_entries, run_studio_render
from .presets import (
    VERIFIED_MANIFEST_PATH,
    list_presets,
    load_catalog,
    load_original_cast,
    rebuild_catalog,
    write_catalog_markdown,
)
from .qa import run_qa_suite
from .renderer.base import get_font
from .renderer.pipeline import render_project, render_single_frame
from .seo import build_seo_pack, extract_thumbnail
from .state import atomic_write_json, load_json


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_doctor(args: argparse.Namespace) -> int:
    caps = detect_capabilities(args.dir)
    if args.json:
        _print_json(caps.to_dict())
        return 0
    print(f"EraTrace v{__version__} — Host Capability Report")
    print(f"  OS / Arch       : {caps.os_name} ({caps.arch})")
    print(f"  Python          : {caps.python_version}")
    print(f"  CPU / RAM / Disk: {caps.cpu_count} cores | {caps.ram_total_gb} GB RAM ({caps.ram_available_gb} GB free) | {caps.disk_free_gb} GB disk free")
    print(f"  FFmpeg / probe  : {'OK' if caps.ffmpeg else 'MISSING'} / {'OK' if caps.ffprobe else 'MISSING'}")
    print(f"  Cairo / NumPy   : {'OK' if caps.has_cairo else 'MISSING'} / {'OK' if caps.has_numpy else 'MISSING'}")
    print(f"  Pillow / RAQM   : {'OK' if caps.has_pillow else 'MISSING'} / {'OK' if caps.has_raqm else 'MISSING'}")
    print(f"  SciPy / eSpeak  : {'OK' if caps.has_scipy else 'MISSING'} / {'OK' if caps.espeak_ng else 'MISSING'}")
    ad = adapter_status()
    print(f"  Node / Chrome   : {'OK' if caps.node else 'MISSING'} / {'OK' if caps.chrome else 'MISSING'}")
    print(f"  Blender / Manim : {'OK' if ad['blender_installed'] else 'MISSING'} / {'OK' if ad['manim_installed'] else 'MISSING'}")
    print(f"  Supported modes : {', '.join(caps.supported_modes)}")
    print(f"  Max rec. target : {caps.recommended_max_resolution}")
    if caps.notes:
        print("  Notes:")
        for n in caps.notes:
            print(f"    - {n}")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    cat = rebuild_catalog() if args.rebuild else load_catalog()
    if args.write_doc:
        write_catalog_markdown(args.write_doc)
    if args.summary:
        _print_json(cat["counts"])
        return 0
    items = list_presets(category=args.category, engine=args.engine)
    if args.json:
        _print_json({"counts": cat["counts"], "presets": items})
        return 0
    c = cat["counts"]
    print(f"EraTrace Catalog — {c['categories']} categories | {c['implemented_executable']} executable | {c['render_verified']} render_verified | {c['roadmap_target']}+ roadmap target")
    for p in items:
        mark = "★" if p.get("is_hero") else " "
        print(f"  {mark} {p['id']:26s} [{p['engine']:6s}] [{p['status']:15s}] {p['category_label']} — {p['name']}")
    return 0


def cmd_brand(args: argparse.Namespace) -> int:
    out = generate_brand_assets(args.out)
    _print_json(out)
    return 0


def cmd_gallery(args: argparse.Namespace) -> int:
    """Render real hero previews across all 19 categories + composite gallery PNG + verified manifest."""
    os.makedirs(args.out, exist_ok=True)
    cast = load_original_cast()
    cat = rebuild_catalog()
    heroes = [p for p in cat["presets"] if p.get("is_hero")]
    tw, th = 480, 270
    rendered_paths: List[tuple[Dict[str, Any], str]] = []
    verified_map: Dict[str, Any] = {}

    sample_scene_base = {
        "characters": ["aarav", "maya"],
        "action": "walk",
        "emotion": "curious",
        "prop": "notebook",
        "prop_owner": "aarav",
    }

    for idx, p in enumerate(heroes):
        scene = {
            **sample_scene_base,
            "camera": p.get("style_params", {}).get("default_camera", "DollyIn"),
            "card": p["category_label"],
            "caption": p["name"],
        }
        img = render_single_frame(tw, th, p, scene, cast, t_local=0.9, duration_s=3.0, frame_idx=idx * 5)
        out_png = os.path.join(args.out, f"preset_{p['id']}.png")
        img.save(out_png)
        rendered_paths.append((p, out_png))
        verified_map[p["id"]] = {"preview": os.path.relpath(out_png), "size": f"{tw}x{th}", "engine": p["engine"]}

    # Composite 4-column visual gallery board
    cols = 4
    rows = (len(rendered_paths) + cols - 1) // cols
    pad = 16
    gw = cols * tw + (cols + 1) * pad
    gh = rows * (th + 38) + pad + 92
    board = Image.new("RGB", (gw, gh), (11, 16, 26))
    d = ImageDraw.Draw(board)
    d.text((pad, 20), "EraTrace Visual Engine Gallery — 19 Real Rendered Category Previews (by Flixora)", fill=(248, 250, 252), font=get_font("sans_bold", 28))
    d.text((pad, 58), "Every panel rendered locally via executable Python/Cairo/NumPy/3D code — zero AI image APIs.", fill=(148, 163, 184), font=get_font("sans_regular", 18))

    flabel = get_font("mono", 14)
    for i, (p, fp) in enumerate(rendered_paths):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = 92 + r * (th + 38)
        im = Image.open(fp).convert("RGB")
        board.paste(im, (x, y))
        d.rectangle((x, y, x + tw, y + th), outline=(56, 78, 110), width=1)
        d.text((x + 4, y + th + 6), f"{p['category']} • {p['name']} [{p['engine']}]", fill=(203, 213, 225), font=flabel)

    gallery_path = os.path.join(args.out, "gallery_19_categories.png")
    board.save(gallery_path)

    atomic_write_json(VERIFIED_MANIFEST_PATH, {"verified_presets": verified_map})
    rebuild_catalog()
    write_catalog_markdown(os.path.join(os.path.dirname(os.path.dirname(args.out)), "docs", "VISUAL_CATALOG.md"))
    _print_json({"gallery": gallery_path, "rendered_count": len(rendered_paths), "verified_manifest": VERIFIED_MANIFEST_PATH})
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    proj_path = scaffold_project(args.dir, title=args.title, preset_id=args.preset, aspect=args.aspect, mode=args.mode)
    _print_json({"project": proj_path, "mode": args.mode})
    return 0


def cmd_channel(args: argparse.Namespace) -> int:
    profile = ChannelProfile(
        channel_name=args.name or "",
        channel_url=args.url or "",
        purpose=args.purpose or "",
        subscribers=args.subs,
        total_views=args.views,
        uploads=args.uploads,
        audience_niche=args.niche or "",
        languages=[x.strip() for x in args.languages.split(",") if x.strip()] if args.languages else [],
        countries=[x.strip() for x in args.countries.split(",") if x.strip()] if args.countries else [],
        publishing_frequency=args.frequency or "",
    )
    _print_json(audit_channel(profile))
    return 0


def cmd_topics(args: argparse.Namespace) -> int:
    hist_path = os.path.join(args.project, "topics.jsonl")
    hist = TopicHistory(hist_path)
    if args.remember:
        added = hist.remember(args.remember, niche=args.niche, category=args.category)
        _print_json({"remembered": added, "title": args.remember, "history_file": hist_path})
        return 0
    if args.list:
        _print_json({"topics": hist.list_all()})
        return 0
    _print_json(build_topic_menu(niche=args.niche))
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    proj = load_json(args.project)
    val = validate_project(proj)
    budget = estimate_render_budget({**proj, "mode": args.mode or proj.get("mode", "PLAN_ONLY")})
    _print_json({"validation": val, "budget": budget})
    return 0 if val["ok"] else 1


def cmd_run_render(args: argparse.Namespace, mode_override: str | None = None) -> int:
    proj = load_json(args.project)
    pdir = os.path.dirname(os.path.abspath(args.project))
    mode = mode_override or args.mode or proj.get("mode", "PREVIEW")
    out = args.out or os.path.join(pdir, f"eratrace_{mode.lower()}.mp4")
    res = render_project(proj, pdir, out, mode=mode, resume=args.resume, retries=args.retries)
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_sfx(args: argparse.Namespace) -> int:
    path = save_sfx_wav(args.name, args.out, duration_s=args.duration, seed=args.seed)
    _print_json({"sfx": args.name, "path": path, "duration_s": args.duration})
    return 0


def cmd_qa(args: argparse.Namespace) -> int:
    proj = load_json(args.project) if args.project and os.path.exists(args.project) else None
    report = run_qa_suite(args.video, project=proj)
    _print_json(report)
    return 0 if report.get("ok") else 1


def cmd_seo(args: argparse.Namespace) -> int:
    proj = load_json(args.project)
    timings = None
    if args.timing and os.path.exists(args.timing):
        timings = load_json(args.timing).get("scenes")
    pack = build_seo_pack(proj, scene_timings=timings)
    if args.video and args.thumbnail:
        pack["thumbnail"] = extract_thumbnail(args.video, args.thumbnail, timestamp_s=args.thumb_at)
    _print_json(pack)
    return 0


def cmd_studio(args: argparse.Namespace) -> int:
    if args.find_style is not None:
        from .engines.style_directory import find_styles

        hits = find_styles(args.find_style, limit=args.limit)
        if args.json:
            _print_json({"query": args.find_style, "count": len(hits), "matches": hits})
            return 0
        print(f"EraTrace Style Search ({len(hits)} matches for '{args.find_style}'):")
        for h in hits:
            print(f"  {h['code']}  {h['display_name']:34s} | {h['suite_name']} | {h['status']}")
            print(f"            cli: {h['exact_cli']}")
        return 0
    if args.check:
        from .engines.upstream_locator import check_upstream_readiness

        report = check_upstream_readiness()
        if args.json:
            _print_json(report)
            return 0 if report["ok"] else 1
        print(f"EraTrace v{__version__} — Built-In Visual Suites Readiness Check")
        print(f"  suites_dir: {report['upstream_dir']} ({'OK' if report['upstream_exists'] else 'MISSING'})")
        labels = {
            "explainer-video": "EraTrace Explainer Suite",
            "stickman-video-director": "EraTrace Stickman Suite",
            "claude-animation-skills": "EraTrace Motion Suite",
            "lemo-opuscar": "EraTrace Cinema Suite",
            "code-cartoon-skill": "EraTrace Cartoon Suite",
        }
        print("  Core 5 EraTrace Suites:")
        for name, st in report["repos"].items():
            flag = "OK" if st["present"] else "MISSING"
            print(f"    - {labels.get(name, name):26s}: {flag}  [{st['cli_engine']}]")
        print("  Runtime npm packages:")
        for k, v in report["runtimes"].items():
            print(f"    - {k:24s}: {'OK' if v else 'MISSING'}")
        print("  Host tools:")
        for k, v in report["tools"].items():
            print(f"    - {k:24s}: {'OK' if v else 'MISSING'}")
        if report["fix_commands"]:
            print("  One-time runtime setup:")
            for cmd in report["fix_commands"]:
                print(f"    {cmd}")
        return 0 if report["ok"] else 1
    if args.list_upstream:
        data = list_upstream_entries(only_pure_code=args.pure_code_only)
        if args.json:
            _print_json(data)
            return 0
        print(f"EraTrace v{__version__} — Isolated MIT Upstream Engines ({data['total']} shown)")
        for eng, counts in data["summary"].items():
            print(f"  [{eng}] {counts}")
        for e in data["entries"]:
            t3 = "3D" if e["uses_three"] else "2D"
            print(f"  {e['id']:36s} [{t3}] [{e['class']}]")
        return 0
    if args.list:
        info = list_studio_engines()
        if args.json:
            _print_json(info)
            return 0
        print(f"EraTrace v{__version__} — Studio Engines & Local Availability")
        for eng, meta in info["engines"].items():
            print(f"  [{eng:11s}] {meta['description']}")
            print(f"     styles: {', '.join(meta['styles'])}")
        print(f"  Upstream dir                 : {info.get('upstream_dir')}")
        print(f"  Upstream three@0.170.0 runtime: {'OK' if info.get('upstream_three_170_installed') else 'NOT INSTALLED (run npm --prefix engines_upstream/_runtime install three@0.170.0)'}")
        if info.get("upstream_audit_summary"):
            print(f"  Upstream audit summary        : {info['upstream_audit_summary']}")
        print("  Local runtime status:")
        for k, v in info["availability"].items():
            flag = "OK" if v.get("available") else "NOT INSTALLED"
            print(f"    - {k:22s}: {flag} ({v.get('license', 'external')})")
        return 0
    resolved_engine = args.engine
    resolved_style = args.style
    if args.style_name:
        from .engines.style_directory import find_styles, resolve_style_by_name

        hit = resolve_style_by_name(args.style_name)
        if not hit:
            cands = find_styles(args.style_name, limit=5)
            msg = f"error: unknown unique EraTrace style '{args.style_name}'."
            if cands:
                msg += " Did you mean: " + ", ".join(f"{c['code']} ({c['display_name']})" for c in cands)
            print(msg, file=sys.stderr)
            return 2
        resolved_engine = hit["cli_engine"]
        resolved_style = hit["cli_style"]
    if not resolved_engine or not args.out:
        print("error: (--engine or --style-name) and --out are required unless --list, --list-upstream, --find-style, or --check is passed", file=sys.stderr)
        return 2
    default_style = STUDIO_ENGINES[resolved_engine]["styles"][0]
    res = run_studio_render(
        engine=resolved_engine,
        style=resolved_style or default_style,
        out_mp4=args.out,
        width=args.width,
        height=args.height,
        fps=args.fps,
        duration_s=args.duration,
        profile=args.profile,
        engine_mode=args.engine_mode,
        allow_optional_ai=args.allow_optional_ai,
        fx_preset=args.fx,
        sfx_name=args.sfx,
        samples=args.samples,
        manim_quality=args.quality,
        title=args.title,
        thumb_png=args.thumb,
        gif_path=args.gif,
        contact_sheet_jpg=args.qa,
        blender_engine=args.blender_engine,
        start_t=args.start_t,
        use_dom_screenshot=args.dom_screenshot,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="eratrace", description="EraTrace — Universal Open-Source AI Video Production Studio (by Flixora)")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("doctor", help="Inspect host CPU, RAM, disk, FFmpeg, Cairo, Pillow/RAQM, and eSpeak NG")
    sp.add_argument("--dir", default=".")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_doctor)

    sp = sub.add_parser("catalog", help="List, filter, or rebuild the visual preset catalog")
    sp.add_argument("--category")
    sp.add_argument("--engine")
    sp.add_argument("--summary", action="store_true")
    sp.add_argument("--rebuild", action="store_true")
    sp.add_argument("--write-doc")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_catalog)

    sp = sub.add_parser("brand", help="Generate original EraTrace logo, icon, and banner assets")
    sp.add_argument("--out", default="assets/brand")
    sp.set_defaults(func=cmd_brand)

    sp = sub.add_parser("gallery", help="Render real preview images for all 19 hero categories")
    sp.add_argument("--out", default="assets/previews")
    sp.set_defaults(func=cmd_gallery)

    sp = sub.add_parser("init", help="Scaffold a starter project.json")
    sp.add_argument("--dir", required=True)
    sp.add_argument("--title", default="Untitled EraTrace Film")
    sp.add_argument("--preset", default="cartoon_sunlit_fable")
    sp.add_argument("--aspect", default="16:9", choices=["9:16", "16:9", "1:1"])
    sp.add_argument("--mode", default="PLAN_ONLY", choices=["PLAN_ONLY", "PREVIEW", "FULL_RENDER"])
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("channel", help="Run honest factual channel onboarding audit")
    sp.add_argument("--name"); sp.add_argument("--url"); sp.add_argument("--purpose")
    sp.add_argument("--subs", type=int); sp.add_argument("--views", type=int); sp.add_argument("--uploads", type=int)
    sp.add_argument("--niche"); sp.add_argument("--languages"); sp.add_argument("--countries"); sp.add_argument("--frequency")
    sp.set_defaults(func=cmd_channel)

    sp = sub.add_parser("topics", help="Generate 10/10/10 topic menu or manage topics.jsonl history")
    sp.add_argument("--project", default=".")
    sp.add_argument("--niche", default="explainers & visual storytelling")
    sp.add_argument("--category", default="custom")
    sp.add_argument("--menu", action="store_true")
    sp.add_argument("--list", action="store_true")
    sp.add_argument("--remember")
    sp.set_defaults(func=cmd_topics)

    sp = sub.add_parser("plan", help="Validate project and compute duration/disk/CPU budget (zero rendering)")
    sp.add_argument("--project", required=True)
    sp.add_argument("--mode", choices=["PLAN_ONLY", "PREVIEW", "FULL_RENDER"])
    sp.set_defaults(func=cmd_plan)

    sp = sub.add_parser("preview", help="Render fast PREVIEW draft + QA contact sheet")
    sp.add_argument("--project", required=True)
    sp.add_argument("--out")
    sp.add_argument("--resume", action="store_true", default=True)
    sp.add_argument("--retries", type=int, default=2)
    sp.set_defaults(func=lambda a: cmd_run_render(a, mode_override="PREVIEW"))

    sp = sub.add_parser("render", help="Render project honoring explicit mode (PLAN_ONLY/PREVIEW/FULL_RENDER)")
    sp.add_argument("--project", required=True)
    sp.add_argument("--out")
    sp.add_argument("--mode", choices=["PLAN_ONLY", "PREVIEW", "FULL_RENDER"])
    sp.add_argument("--resume", action="store_true", default=True)
    sp.add_argument("--no-resume", dest="resume", action="store_false")
    sp.add_argument("--retries", type=int, default=2)
    sp.set_defaults(func=lambda a: cmd_run_render(a, mode_override=None))

    sp = sub.add_parser("sfx", help="Synthesize original procedural foley WAV")
    sp.add_argument("--name", required=True, choices=["whoosh", "paper_rustle", "footstep", "rain_ambience", "wind_ambience", "impact", "chime", "riser", "heartbeat"])
    sp.add_argument("--out", required=True)
    sp.add_argument("--duration", type=float, default=0.6)
    sp.add_argument("--seed", type=int, default=42)
    sp.set_defaults(func=cmd_sfx)

    sp = sub.add_parser("qa", help="Run real QA verification suite on rendered video")
    sp.add_argument("--video", required=True)
    sp.add_argument("--project")
    sp.set_defaults(func=cmd_qa)

    sp = sub.add_parser("seo", help="Build YouTube SEO pack and optional thumbnail PNG")
    sp.add_argument("--project", required=True)
    sp.add_argument("--timing")
    sp.add_argument("--video")
    sp.add_argument("--thumbnail")
    sp.add_argument("--thumb-at", type=float, default=1.0)
    sp.set_defaults(func=cmd_seo)

    sp = sub.add_parser("studio", help="Run any EraTrace Studio engine by engine flag or unique EraTrace --style-name / code")
    sp.add_argument("--list", action="store_true", help="List all engines, styles, and honest local availability")
    sp.add_argument("--check", action="store_true", help="Check all 5 named EraTrace suites, npm runtimes, and host tools")
    sp.add_argument("--find-style", nargs="?", const="", help="Search all 254 unique EraTrace visual styles by name, code, or keyword")
    sp.add_argument("--limit", type=int, default=25, help="Max results returned by --find-style")
    sp.add_argument("--style-name", help="Render directly by unique EraTrace style name (e.g. 'Atlantic Data Globe') or code (e.g. 'ET-EX-001')")
    sp.add_argument("--list-upstream", action="store_true", help="List all 230 audited Explainer & Cinema entries")
    sp.add_argument("--pure-code-only", action="store_true", help="Filter --list-upstream to pure_code_webgl_or_canvas entries")
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--engine", choices=list(STUDIO_ENGINES.keys()))
    sp.add_argument("--style")
    sp.add_argument("--out")
    sp.add_argument("--width", type=int)
    sp.add_argument("--height", type=int)
    sp.add_argument("--fps", type=int)
    sp.add_argument("--duration", type=float, default=10.0)
    sp.add_argument("--start-t", type=float, default=0.0, help="Start timestamp (seconds) for upstream engine playback")
    sp.add_argument("--dom-screenshot", action="store_true", help="Capture full DOM overlays instead of canvas.toDataURL() for upstream engines")
    sp.add_argument("--profile", default="cpu", choices=["cpu", "gpu", "lightweight"])
    sp.add_argument("--engine-mode", default="pure_code", choices=["pure_code", "ai_assisted", "hybrid_code_ai"])
    sp.add_argument("--allow-optional-ai", action="store_true")
    sp.add_argument("--fx", choices=["clean", "film_35mm", "vhs_analog", "noir_silver", "warm_cinema", "crt_bloom"])
    sp.add_argument("--sfx", choices=["whoosh", "paper_rustle", "footstep", "rain_ambience", "wind_ambience", "impact", "chime", "riser", "heartbeat"])
    sp.add_argument("--samples", type=int, default=12, help="Blender Cycles sample count")
    sp.add_argument("--blender-engine", default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE"])
    sp.add_argument("--quality", default="h", choices=["l", "m", "h"], help="Manim quality flag")
    sp.add_argument("--title", default="EraTrace Studio Demo")
    sp.add_argument("--thumb")
    sp.add_argument("--gif")
    sp.add_argument("--qa")
    sp.set_defaults(func=cmd_studio)

    return p


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))
