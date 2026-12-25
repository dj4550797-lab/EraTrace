"""Portable cross-agent installer for EraTrace (by Flixora).

Installs EraTrace cleanly into any compatible Agent Skills host:
  - antigravity  (.agents/skills/eratrace/)
  - codex        (.agents/skills/eratrace/)
  - claude       (.claude/skills/eratrace/)
  - gemini       (.gemini/skills/eratrace/)
  - cursor       (.cursor/rules/eratrace.mdc + .agents/skills/eratrace/)
  - chatgpt      (outputs portable instruction pack markdown)
  - generic      (<dest>/eratrace/)

5-Repo Native Engine Support:
  - Always writes `.eratrace_repo.json` pointing to this clone's `engines_upstream/`
    so installed agents in other workspaces find all 5 MIT upstream engines seamlessly.
  - Pass `--with-upstream` to copy all 5 core MIT upstream repos directly (~63 MB,
    excluding gitignored `_runtime/` & `node_modules/`, preserving every LICENSE).
  - Pass `--with-all-upstream` to also include optional extra upstream suites
    (`claude-animated-shorts`, `pixelfx`, `earshot`).
  - Pass `--setup-runtime` to install runtime-only npm deps (`three@0.170.0`,
    `gsap`, `@napi-rs/canvas`, `three@0.159.0`) into `<upstream_dir>/_runtime/`.
  - Pass `--check` to verify all 5 named repos, runtimes, and host tools.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from eratrace.engines.upstream_locator import (  # noqa: E402
    CORE_FIVE_REPOS,
    OPTIONAL_EXTRA_REPOS,
    POINTER_FILE,
    check_upstream_readiness,
)

SKILL_FILES = ["SKILL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "requirements.txt"]
SKILL_DIRS = ["references", "presets", "eratrace", "examples"]
EXTRA_SCRIPTS = ["scripts/setup_runtime.sh", "scripts/render_all_266_40s.py"]

AGENT_TARGETS: Dict[str, str] = {
    "antigravity": ".agents/skills/eratrace",
    "codex": ".agents/skills/eratrace",
    "claude": ".claude/skills/eratrace",
    "gemini": ".gemini/skills/eratrace",
    "cursor": ".agents/skills/eratrace",
    "generic": "eratrace",
}


def _copy_upstream_repos(src_up: str, dst_up: str, include_extras: bool = False) -> List[str]:
    names = list(CORE_FIVE_REPOS.keys())
    if include_extras:
        names.extend(OPTIONAL_EXTRA_REPOS)
    os.makedirs(dst_up, exist_ok=True)
    copied_names: List[str] = []
    ignore = shutil.ignore_patterns("_runtime", "node_modules", "__pycache__", "*.pyc", ".git")
    for name in names:
        s = os.path.join(src_up, name)
        if not os.path.isdir(s):
            continue
        d = os.path.join(dst_up, name)
        if os.path.exists(d):
            shutil.rmtree(d)
        shutil.copytree(s, d, ignore=ignore)
        copied_names.append(name)
    return copied_names


def setup_runtime_deps(upstream_dir: str) -> Dict[str, Any]:
    """Install runtime-only npm deps into `<upstream_dir>/_runtime/` (never redistributed in git)."""
    npm = shutil.which("npm")
    if not npm:
        return {"ok": False, "error": "npm is required to install optional JS rendering runtimes."}
    rt_dir = os.path.join(upstream_dir, "_runtime")
    rt_159 = os.path.join(rt_dir, "three159")
    os.makedirs(rt_dir, exist_ok=True)
    os.makedirs(rt_159, exist_ok=True)
    steps = [
        [npm, "--prefix", rt_dir, "install", "--no-audit", "--no-fund", "three@0.170.0", "gsap", "@napi-rs/canvas"],
        [npm, "--prefix", rt_159, "install", "--no-audit", "--no-fund", "three@0.159.0"],
    ]
    results = []
    for cmd in steps:
        proc = subprocess.run(cmd, capture_output=True, text=True, shell=False)
        results.append({"cmd": " ".join(cmd), "rc": proc.returncode, "stderr": proc.stderr[-400:]})
        if proc.returncode != 0:
            return {"ok": False, "steps": results}
    return {"ok": True, "steps": results, "readiness": check_upstream_readiness(Path(upstream_dir))}


def install_for_agent(
    agent: str,
    target_root: str,
    *,
    with_upstream: bool = False,
    with_all_upstream: bool = False,
    setup_runtime: bool = False,
) -> Dict[str, Any]:
    agent = agent.lower().strip()
    target_root = os.path.abspath(target_root)
    os.makedirs(target_root, exist_ok=True)
    copied: List[str] = []

    if agent == "chatgpt":
        src = os.path.join(REPO_ROOT, "installers", "agents", "chatgpt-instructions.md")
        dst = os.path.join(target_root, "eratrace-chatgpt-instructions.md")
        shutil.copy2(src, dst)
        copied.append(dst)
        return {"ok": True, "agent": agent, "dest": dst, "copied": copied, "mode": "PLAN_ONLY"}

    if agent not in AGENT_TARGETS:
        raise ValueError(f"Unsupported agent '{agent}'. Choose from: {', '.join(sorted(AGENT_TARGETS))}, chatgpt")

    dest = os.path.join(target_root, AGENT_TARGETS[agent])
    if os.path.abspath(dest) == os.path.abspath(REPO_ROOT):
        res: Dict[str, Any] = {"ok": True, "agent": agent, "dest": dest, "copied": [], "note": "Already at destination."}
        if setup_runtime:
            res["runtime_setup"] = setup_runtime_deps(os.path.join(REPO_ROOT, "engines_upstream"))
        return res
    os.makedirs(dest, exist_ok=True)

    for fn in SKILL_FILES:
        src = os.path.join(REPO_ROOT, fn)
        if os.path.exists(src):
            dst = os.path.join(dest, fn)
            shutil.copy2(src, dst)
            copied.append(dst)

    for dn in SKILL_DIRS:
        src = os.path.join(REPO_ROOT, dn)
        if os.path.isdir(src):
            dst = os.path.join(dest, dn)
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".eratrace_cache", ".eratrace_tmp"))
            copied.append(dst)

    for rel in EXTRA_SCRIPTS:
        src = os.path.join(REPO_ROOT, rel)
        if os.path.exists(src):
            dst = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)

    src_up = os.path.join(REPO_ROOT, "engines_upstream")
    upstream_copied: List[str] = []
    if with_upstream or with_all_upstream:
        dst_up = os.path.join(dest, "engines_upstream")
        upstream_copied = _copy_upstream_repos(src_up, dst_up, include_extras=with_all_upstream)
        active_upstream = dst_up
        copied.append(dst_up)
    else:
        active_upstream = src_up

    # Always write repo pointer so installed skill in any workspace finds all 5 upstream engines
    pointer = {
        "repo_root": REPO_ROOT,
        "upstream_dir": active_upstream,
        "copied_upstream": bool(upstream_copied),
        "core_five_repos": {k: v["source_repo"] for k, v in CORE_FIVE_REPOS.items()},
    }
    ptr_path = os.path.join(dest, POINTER_FILE)
    with open(ptr_path, "w", encoding="utf-8") as fh:
        json.dump(pointer, fh, indent=2)
    copied.append(ptr_path)

    if agent == "cursor":
        rule_src = os.path.join(REPO_ROOT, "installers", "agents", "cursor-rule.mdc")
        rule_dst_dir = os.path.join(target_root, ".cursor", "rules")
        os.makedirs(rule_dst_dir, exist_ok=True)
        rule_dst = os.path.join(rule_dst_dir, "eratrace.mdc")
        shutil.copy2(rule_src, rule_dst)
        copied.append(rule_dst)

    out: Dict[str, Any] = {
        "ok": True,
        "agent": agent,
        "dest": dest,
        "copied_count": len(copied),
        "upstream_dir": active_upstream,
        "upstream_copied": upstream_copied,
        "core_five_repos": list(CORE_FIVE_REPOS.keys()),
    }
    if setup_runtime:
        out["runtime_setup"] = setup_runtime_deps(active_upstream)
        out["ok"] = bool(out["runtime_setup"].get("ok"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Install EraTrace skill (with 5-repo native engine support) for a target AI agent.")
    ap.add_argument("--agent", choices=list(AGENT_TARGETS.keys()) + ["chatgpt"])
    ap.add_argument("--target", default=".", help="Target workspace root directory")
    ap.add_argument("--with-upstream", action="store_true", help="Copy all 5 core MIT upstream repos (~63 MB, excl. _runtime) into the install")
    ap.add_argument("--with-all-upstream", action="store_true", help="Copy all 5 core + 3 optional extra upstream repos into the install")
    ap.add_argument("--setup-runtime", action="store_true", help="Install runtime-only npm deps (three@0.170.0, gsap, @napi-rs/canvas, three@0.159.0)")
    ap.add_argument("--check", action="store_true", help="Check readiness of all 5 named repos, npm runtimes, and host tools")
    args = ap.parse_args()

    if args.check:
        report = check_upstream_readiness()
        print(json.dumps(report, indent=2))
        return 0 if report["ok"] else 1

    if not args.agent:
        if args.setup_runtime:
            res = setup_runtime_deps(os.path.join(REPO_ROOT, "engines_upstream"))
            print(json.dumps(res, indent=2))
            return 0 if res["ok"] else 1
        ap.error("--agent is required unless --check or --setup-runtime is passed")

    res = install_for_agent(
        args.agent,
        args.target,
        with_upstream=args.with_upstream,
        with_all_upstream=args.with_all_upstream,
        setup_runtime=args.setup_runtime,
    )
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
