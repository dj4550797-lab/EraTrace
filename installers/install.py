"""Portable cross-agent installer for EraTrace (by Flixora).

Installs EraTrace cleanly into any compatible Agent Skills host:
  - antigravity  (.agents/skills/eratrace/)
  - codex        (.agents/skills/eratrace/)
  - claude       (.claude/skills/eratrace/)
  - gemini       (.gemini/skills/eratrace/)
  - cursor       (.cursor/rules/eratrace.mdc + .agents/skills/eratrace/)
  - chatgpt      (outputs portable instruction pack markdown)
  - generic      (<dest>/eratrace/)
"""

from __future__ import annotations

import argparse
import os
import shutil
from typing import Dict, List


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_FILES = ["SKILL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "requirements.txt"]
SKILL_DIRS = ["references", "presets", "eratrace", "examples"]

AGENT_TARGETS: Dict[str, str] = {
    "antigravity": ".agents/skills/eratrace",
    "codex": ".agents/skills/eratrace",
    "claude": ".claude/skills/eratrace",
    "gemini": ".gemini/skills/eratrace",
    "cursor": ".agents/skills/eratrace",
    "generic": "eratrace",
}


def install_for_agent(agent: str, target_root: str) -> Dict[str, object]:
    agent = agent.lower().strip()
    target_root = os.path.abspath(target_root)
    os.makedirs(target_root, exist_ok=True)
    copied: List[str] = []

    if agent == "chatgpt":
        src = os.path.join(REPO_ROOT, "installers", "agents", "chatgpt-instructions.md")
        dst = os.path.join(target_root, "eratrace-chatgpt-instructions.md")
        shutil.copy2(src, dst)
        copied.append(dst)
        return {"ok": True, "agent": agent, "dest": dst, "copied": copied}

    if agent not in AGENT_TARGETS:
        raise ValueError(f"Unsupported agent '{agent}'. Choose from: {', '.join(sorted(AGENT_TARGETS))}, chatgpt")

    dest = os.path.join(target_root, AGENT_TARGETS[agent])
    if os.path.abspath(dest) == os.path.abspath(REPO_ROOT):
        return {"ok": True, "agent": agent, "dest": dest, "copied": [], "note": "Already at destination."}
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

    if agent == "cursor":
        rule_src = os.path.join(REPO_ROOT, "installers", "agents", "cursor-rule.mdc")
        rule_dst_dir = os.path.join(target_root, ".cursor", "rules")
        os.makedirs(rule_dst_dir, exist_ok=True)
        rule_dst = os.path.join(rule_dst_dir, "eratrace.mdc")
        shutil.copy2(rule_src, rule_dst)
        copied.append(rule_dst)

    return {"ok": True, "agent": agent, "dest": dest, "copied_count": len(copied)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Install EraTrace skill for a target AI agent.")
    ap.add_argument("--agent", required=True, choices=list(AGENT_TARGETS.keys()) + ["chatgpt"])
    ap.add_argument("--target", default=".", help="Target workspace root directory")
    args = ap.parse_args()
    import json

    print(json.dumps(install_for_agent(args.agent, args.target), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
