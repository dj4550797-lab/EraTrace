"""Build versioned EraTrace release ZIP bundles + SHA-256 checksums."""

from __future__ import annotations

import argparse
import hashlib
import os
import zipfile
from typing import List


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "1.0.0"

INCLUDE_ROOT_FILES = [
    "SKILL.md",
    "README.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "pyproject.toml",
    "requirements.txt",
    "Makefile",
]
INCLUDE_DIRS_SKILL = ["references", "presets", "eratrace", "examples", ".agents"]
INCLUDE_DIRS_FULL = ["references", "presets", "eratrace", "examples", ".agents", "docs", "installers", "assets", "tests"]


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_zip(out_zip: str, root_files: List[str], dirs: List[str]) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_zip)), exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in root_files:
            fp = os.path.join(REPO_ROOT, fn)
            if os.path.exists(fp):
                zf.write(fp, arcname=f"eratrace/{fn}")
        for dn in dirs:
            dp = os.path.join(REPO_ROOT, dn)
            if not os.path.isdir(dp):
                continue
            for root, _, files in os.walk(dp):
                if "__pycache__" in root or ".pytest_cache" in root or ".eratrace_cache" in root:
                    continue
                for fn in files:
                    if fn.endswith((".pyc", ".pyo", ".partial")):
                        continue
                    fp = os.path.join(root, fn)
                    rel = os.path.relpath(fp, REPO_ROOT)
                    zf.write(fp, arcname=f"eratrace/{rel}")
    return out_zip


def main() -> int:
    ap = argparse.ArgumentParser(description="Package EraTrace versioned release ZIPs.")
    ap.add_argument("--out", default="dist")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    skill_zip = _write_zip(
        os.path.join(args.out, f"eratrace-skill-v{VERSION}.zip"),
        ["SKILL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "requirements.txt", "README.md"],
        INCLUDE_DIRS_SKILL,
    )
    studio_zip = _write_zip(
        os.path.join(args.out, f"eratrace-studio-v{VERSION}.zip"),
        INCLUDE_ROOT_FILES,
        INCLUDE_DIRS_FULL,
    )
    checksums_path = os.path.join(args.out, f"SHA256SUMS-v{VERSION}.txt")
    lines = []
    for z in (skill_zip, studio_zip):
        digest = _sha256_file(z)
        lines.append(f"{digest}  {os.path.basename(z)}")
        print(f"Packaged: {z} ({os.path.getsize(z)} bytes) sha256={digest[:16]}...")
    with open(checksums_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"Checksums: {checksums_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
