"""EraTrace Unique Style Directory lookup and name-to-engine resolver.

Enables any AI agent or user to recognize, search, and render any of the 254
built-in EraTrace visual styles strictly by its unique EraTrace Style Name
(e.g. "Atlantic Data Globe") or Style Code (e.g. "ET-EX-001"), while also
accepting raw slugs/IDs as fallback.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

_PKG_ROOT = Path(__file__).resolve().parents[2]
DIRECTORY_PATH = _PKG_ROOT / "presets" / "style_directory.json"


def load_style_directory(path: Optional[os.PathLike[str] | str] = None) -> Dict[str, Any]:
    p = Path(path) if path else DIRECTORY_PATH
    if not p.exists():
        raise FileNotFoundError(f"Style directory not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def find_styles(query: str, *, limit: int = 20, path: Optional[os.PathLike[str] | str] = None) -> List[Dict[str, Any]]:
    """Search unique EraTrace styles by code, display name, slug, suite, or tech."""
    q = (query or "").strip().lower()
    entries = load_style_directory(path).get("styles", [])
    if not q:
        return entries[:limit]

    exact: List[Dict[str, Any]] = []
    partial: List[Dict[str, Any]] = []
    for e in entries:
        code = e["code"].lower()
        name = e["display_name"].lower()
        eid = e["id"].lower()
        slug = e["slug"].lower()
        if q in (code, name, eid, slug):
            exact.append(e)
        elif q in f"{code} {name} {eid} {slug} {e['suite_name']} {e['tech']}".lower():
            partial.append(e)
    return (exact + partial)[:limit]


def resolve_style_by_name(query: str, *, path: Optional[os.PathLike[str] | str] = None) -> Optional[Dict[str, Any]]:
    """Resolve a single unique EraTrace style record strictly by name, code, ID, or slug."""
    q = (query or "").strip().lower()
    if not q:
        return None
    entries = load_style_directory(path).get("styles", [])
    for field in ("code", "display_name", "id", "slug"):
        matches = [e for e in entries if e[field].lower() == q]
        if len(matches) == 1:
            return matches[0]
    # Substring fallback ONLY when unambiguous (single match)
    sub = [e for e in entries if q in e["display_name"].lower() or q in e["slug"].lower()]
    if len(sub) == 1:
        return sub[0]
    return None
