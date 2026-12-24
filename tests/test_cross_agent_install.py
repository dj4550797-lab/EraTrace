import os
import yaml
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

    assert (tmp_path / "cursor" / ".cursor" / "rules" / "eratrace.mdc").exists()

    cg = install_for_agent("chatgpt", str(tmp_path / "chatgpt"))
    assert os.path.exists(cg["dest"])
