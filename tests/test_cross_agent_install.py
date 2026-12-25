import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

from eratrace.engines.upstream_locator import (
    CORE_FIVE_REPOS,
    POINTER_FILE,
    check_upstream_readiness,
    resolve_upstream_dir,
)
from installers.install import install_for_agent


def test_cross_agent_install_targets(tmp_path):
    for agent in ("antigravity", "codex", "claude", "gemini", "cursor", "generic"):
        dest_root = tmp_path / agent
        res = install_for_agent(agent, str(dest_root))
        assert res["ok"] is True
        skill_md = os.path.join(res["dest"], "SKILL.md")
        assert os.path.exists(skill_md)
        txt = open(skill_md, "r", encoding="utf-8").read()
        assert txt.startswith("---\n")
        front = txt.split("---", 2)[1]
        meta = yaml.safe_load(front)
        assert meta["name"] == "eratrace"
        assert meta["license"] == "MIT"
        # Named 5-repo reference & repo pointer must always be installed
        assert os.path.exists(os.path.join(res["dest"], "references", "five-repo-engines.md"))
        assert os.path.exists(os.path.join(res["dest"], "scripts", "setup_runtime.sh"))
        ptr_path = os.path.join(res["dest"], POINTER_FILE)
        assert os.path.exists(ptr_path)
        ptr = json.loads(open(ptr_path, encoding="utf-8").read())
        assert set(ptr["core_five_repos"].keys()) == set(CORE_FIVE_REPOS.keys())
        assert os.path.isdir(ptr["upstream_dir"])
        assert resolve_upstream_dir(Path(res["dest"])).resolve() == Path(ptr["upstream_dir"]).resolve()

    assert (tmp_path / "cursor" / ".cursor" / "rules" / "eratrace.mdc").exists()

    cg = install_for_agent("chatgpt", str(tmp_path / "chatgpt"))
    assert os.path.exists(cg["dest"])
    assert cg["mode"] == "PLAN_ONLY"


def test_install_with_upstream_copies_all_five_without_runtime(tmp_path):
    res = install_for_agent("claude", str(tmp_path / "self_contained"), with_upstream=True)
    assert res["ok"] is True
    assert set(res["upstream_copied"]) == set(CORE_FIVE_REPOS.keys())
    dst_up = Path(res["dest"]) / "engines_upstream"
    assert dst_up.is_dir()
    assert not (dst_up / "_runtime").exists()
    for name, info in CORE_FIVE_REPOS.items():
        assert (dst_up / name / info["marker"]).exists(), f"Missing marker for {name}"
    assert resolve_upstream_dir(Path(res["dest"])).resolve() == dst_up.resolve()


def test_upstream_readiness_and_cross_cwd_cli(monkeypatch):
    report = check_upstream_readiness()
    assert set(report["repos"].keys()) == set(CORE_FIVE_REPOS.keys())
    for name, st in report["repos"].items():
        assert st["present"] is True, f"Core repo missing: {name}"
    repo_root = str(Path(__file__).resolve().parents[1])
    env = os.environ.copy()
    env["PYTHONPATH"] = repo_root
    proc = subprocess.run(
        [sys.executable, "-m", "eratrace", "studio", "--check", "--json"],
        cwd="/tmp",
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["ok"] is True
    assert len(data["missing_repos"]) == 0
    assert len(data["missing_runtimes"]) == 0

    # Also verify env override works cleanly
    monkeypatch.setenv("ERATRACE_UPSTREAM_DIR", str(Path(repo_root) / "engines_upstream"))
    assert resolve_upstream_dir(Path("/tmp")).resolve() == (Path(repo_root) / "engines_upstream").resolve()
