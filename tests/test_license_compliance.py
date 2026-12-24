import os
import re

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_required_legal_and_security_files_exist():
    for fn in ("LICENSE", "THIRD_PARTY_NOTICES.md", "SECURITY.md", "CONTRIBUTING.md", "CHANGELOG.md"):
        p = os.path.join(REPO_ROOT, fn)
        assert os.path.exists(p) and os.path.getsize(p) > 200, f"Missing or empty: {fn}"
    lic = open(os.path.join(REPO_ROOT, "LICENSE"), encoding="utf-8").read()
    assert "MIT License" in lic and "Flixora" in lic
    notices = open(os.path.join(REPO_ROOT, "THIRD_PARTY_NOTICES.md"), encoding="utf-8").read()
    for pkg in ("FFmpeg", "pycairo", "Pillow", "numpy", "eSpeak NG"):
        assert pkg in notices


def test_no_paid_api_keys_or_shell_true_in_engine():
    forbidden = re.compile(r"(OPENAI_API_KEY|ELEVENLABS_API_KEY|RUNWAY_API_KEY|shell\s*=\s*True)")
    pkg_dir = os.path.join(REPO_ROOT, "eratrace")
    for root, _, files in os.walk(pkg_dir):
        for fn in files:
            if not fn.endswith(".py"):
                continue
            txt = open(os.path.join(root, fn), encoding="utf-8").read()
            m = forbidden.search(txt)
            assert m is None, f"Forbidden pattern '{m.group(0)}' found in {fn}"


def test_no_private_research_leaked_into_repo():
    assert not os.path.exists(os.path.join(REPO_ROOT, "private_research"))
    assert not os.path.exists(os.path.join(REPO_ROOT, "papercut-v10-pro"))
