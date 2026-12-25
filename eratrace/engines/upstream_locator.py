"""Unified path resolver and readiness checker for the 5 isolated MIT upstream engines.

Allows EraTrace installed into any Agent Skills workspace (Antigravity, Codex,
Claude Code, Gemini CLI, Cursor, generic) to locate `engines_upstream/` and
`engines_upstream/_runtime/` reliably regardless of current working directory.

Resolution priority for `resolve_upstream_dir()`:
  1. `ERATRACE_UPSTREAM_DIR` environment variable
  2. `<ERATRACE_HOME>/engines_upstream`
  3. `<package_root>/engines_upstream` (when copied via `--with-upstream` or running in-repo)
  4. `<package_root>/.eratrace_repo.json` -> `upstream_dir` (written automatically by `install.py`)
  5. `<cwd>/engines_upstream`
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
POINTER_FILE = ".eratrace_repo.json"

CORE_FIVE_REPOS: Dict[str, Dict[str, Any]] = {
    "explainer-video": {
        "source_repo": "doorlessai/explainer-video",
        "license": "MIT",
        "cli_engine": "upstream",
        "style_prefix": "ev:",
        "runtime_deps": ["three@0.170.0"],
        "verified_summary": "127/132 pure-code (5 embedded raster); supports native 16:9 & 9:16 ExplainerStage",
        "marker": "core/runtime/stage.js",
    },
    "stickman-video-director": {
        "source_repo": "doorlessai/stickman-video-director",
        "license": "MIT",
        "cli_engine": "stickman_native",
        "style_prefix": "",
        "runtime_deps": ["@napi-rs/canvas"],
        "verified_summary": "b10-window + b5-causal-interruption + b5-mei-event-relay verified (40s showcase)",
        "marker": "skills/directing-stickman-videos/examples/b10-window/stage.cjs",
    },
    "claude-animation-skills": {
        "source_repo": "artemnovitckii/claude-animation-skills",
        "license": "MIT (runtime GSAP not redistributed)",
        "cli_engine": "claude_anim",
        "style_prefix": "",
        "runtime_deps": ["gsap", "three@0.170.0"],
        "verified_summary": "12/13 template styles verified as standalone MP4s (vox needs offline asset)",
        "marker": "skills/kurzgesagt/template.html",
    },
    "lemo-opuscar": {
        "source_repo": "lemomo-ai/lemo-opuscar",
        "license": "MIT code only (CC-BY-NC-4.0 docs & Clawd excluded)",
        "cli_engine": "upstream",
        "style_prefix": "lo:",
        "runtime_deps": ["three@0.170.0"],
        "verified_summary": "87/98 pure-code (8 local img, 2 Polyhaven HDR, 1 no HTML, 1 excluded trademark)",
        "marker": "styles/bauhaus-shapes/demo/index.html",
    },
    "code-cartoon-skill": {
        "source_repo": "krisuuu2/code-cartoon-skill",
        "license": "MIT",
        "cli_engine": "code_cartoon",
        "style_prefix": "",
        "runtime_deps": ["three@0.159.0"],
        "verified_summary": "balloon.html continuous multi-style engine (8/16 CPU-fast MP4s; book/chrome need GPU)",
        "marker": "example/balloon.html",
    },
}

OPTIONAL_EXTRA_REPOS: List[str] = [
    "claude-animated-shorts",
    "pixelfx",
    "earshot",
]

RUNTIME_INSTALL_CMDS: List[str] = [
    "npm --prefix engines_upstream/_runtime install three@0.170.0 gsap @napi-rs/canvas",
    "npm --prefix engines_upstream/_runtime/three159 install three@0.159.0",
]


def _read_pointer(base: Path) -> Optional[Path]:
    ptr = base / POINTER_FILE
    if not ptr.exists():
        return None
    try:
        data = json.loads(ptr.read_text(encoding="utf-8"))
        raw = data.get("upstream_dir") or ""
        if raw:
            cand = Path(raw)
            if cand.is_dir():
                return cand.resolve()
        rr = data.get("repo_root") or ""
        if rr:
            cand = Path(rr) / "engines_upstream"
            if cand.is_dir():
                return cand.resolve()
    except Exception:
        return None
    return None


def resolve_upstream_dir(start_root: Optional[Path] = None) -> Path:
    """Resolve the active `engines_upstream/` directory across any agent install."""
    env_up = os.environ.get("ERATRACE_UPSTREAM_DIR")
    if env_up:
        p = Path(env_up).expanduser().resolve()
        if p.is_dir():
            return p

    env_home = os.environ.get("ERATRACE_HOME")
    if env_home:
        p = Path(env_home).expanduser().resolve() / "engines_upstream"
        if p.is_dir():
            return p

    roots = [start_root.resolve()] if start_root else []
    roots.append(PACKAGE_ROOT)

    for root in roots:
        local = root / "engines_upstream"
        if local.is_dir() and any((local / name).is_dir() for name in CORE_FIVE_REPOS):
            return local.resolve()
        ptr = _read_pointer(root)
        if ptr is not None:
            return ptr

    cwd_up = Path.cwd() / "engines_upstream"
    if cwd_up.is_dir():
        return cwd_up.resolve()

    return (PACKAGE_ROOT / "engines_upstream").resolve()


def resolve_repo_root(start_root: Optional[Path] = None) -> Path:
    """Return the root directory owning the active `engines_upstream/` (fallback: PACKAGE_ROOT)."""
    up = resolve_upstream_dir(start_root)
    if up.is_dir():
        return up.parent.resolve()
    return PACKAGE_ROOT


def runtime_paths(upstream_dir: Optional[Path] = None) -> Dict[str, Path]:
    up = (upstream_dir or resolve_upstream_dir()).resolve()
    rt_nm = up / "_runtime" / "node_modules"
    return {
        "upstream_dir": up,
        "runtime_dir": up / "_runtime",
        "runtime_nm": rt_nm,
        "three_170": rt_nm / "three",
        "gsap_min": rt_nm / "gsap" / "dist" / "gsap.min.js",
        "napi_canvas": rt_nm / "@napi-rs" / "canvas",
        "three_159": up / "_runtime" / "three159" / "node_modules" / "three",
    }


def check_upstream_readiness(upstream_dir: Optional[Path] = None) -> Dict[str, Any]:
    """Inspect all 5 named core repos, runtime npm deps, and host rendering binaries."""
    rp = runtime_paths(upstream_dir)
    up = rp["upstream_dir"]

    repos_status: Dict[str, Dict[str, Any]] = {}
    missing_repos: List[str] = []
    for name, info in CORE_FIVE_REPOS.items():
        repo_path = up / name
        marker_ok = (repo_path / info["marker"]).exists() if repo_path.is_dir() else False
        if not marker_ok:
            missing_repos.append(name)
        repos_status[name] = {
            "source_repo": info["source_repo"],
            "present": marker_ok,
            "path": str(repo_path),
            "cli_engine": info["cli_engine"],
            "license": info["license"],
            "runtime_deps": info["runtime_deps"],
            "verified_summary": info["verified_summary"],
        }

    optional_present = [n for n in OPTIONAL_EXTRA_REPOS if (up / n).is_dir()]

    runtimes = {
        "three@0.170.0": rp["three_170"].is_dir(),
        "gsap": rp["gsap_min"].is_file(),
        "@napi-rs/canvas": rp["napi_canvas"].is_dir(),
        "three@0.159.0": rp["three_159"].is_dir(),
    }
    tools = {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
        "espeak-ng": shutil.which("espeak-ng") is not None,
        "node": shutil.which("node") is not None,
        "npm": shutil.which("npm") is not None,
        "playwright": importlib.util.find_spec("playwright") is not None,
    }

    missing_runtimes = [k for k, v in runtimes.items() if not v]
    missing_tools = [k for k, v in tools.items() if not v]
    fix_commands: List[str] = []
    if any(k in missing_runtimes for k in ("three@0.170.0", "gsap", "@napi-rs/canvas")):
        fix_commands.append(f'npm --prefix "{rp["runtime_dir"]}" install three@0.170.0 gsap @napi-rs/canvas')
    if "three@0.159.0" in missing_runtimes:
        fix_commands.append(f'npm --prefix "{rp["runtime_dir"] / "three159"}" install three@0.159.0')

    return {
        "ok": (not missing_repos and not missing_runtimes and tools["ffmpeg"] and tools["playwright"]),
        "upstream_dir": str(up),
        "upstream_exists": up.is_dir(),
        "repos": repos_status,
        "optional_extra_repos_present": optional_present,
        "runtimes": runtimes,
        "tools": tools,
        "missing_repos": missing_repos,
        "missing_runtimes": missing_runtimes,
        "missing_tools": missing_tools,
        "fix_commands": fix_commands,
    }
