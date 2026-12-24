"""YouTube SEO pack generator & thumbnail extractor grounded strictly in real timings."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional


def _fmt_chapter_ts(sec: float) -> str:
    s = int(max(0.0, sec))
    hh, rem = divmod(s, 3600)
    mm, ss = divmod(rem, 60)
    return f"{hh}:{mm:02d}:{ss:02d}" if hh > 0 else f"{mm:02d}:{ss:02d}"


def build_seo_pack(
    project: Dict[str, Any],
    scene_timings: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Generate honest YouTube titles, chaptered description from actual timings, and tags <= 500 chars."""
    title = project.get("title", "EraTrace Video").strip()
    niche = project.get("niche", "Visual Storytelling")
    preset_id = project.get("preset_id", "")

    titles = [
        title,
        f"{title} — Visual Breakdown",
        f"The Real Story Behind {title}",
        f"{title}: Explained Step by Step",
        f"Why {title} Still Matters Today",
    ]

    # Build chapters ONLY from actual timings if supplied, otherwise planned scene durations
    chapters: List[str] = []
    seen_ch = set()
    cursor = 0.0
    for idx, sc in enumerate(project.get("scenes", [])):
        ch_name = sc.get("chapter") or sc.get("card") or f"Part {idx + 1}"
        if scene_timings and idx < len(scene_timings):
            ts = float(scene_timings[idx].get("start_s", cursor))
            dur = float(scene_timings[idx].get("duration_s", sc.get("duration_s", 3.0)))
        else:
            ts = cursor
            dur = float(sc.get("duration_s", 3.0))
        if ch_name not in seen_ch:
            chapters.append(f"{_fmt_chapter_ts(ts)} {ch_name}")
            seen_ch.add(ch_name)
        cursor += dur

    base_tags = [
        "eratrace",
        "flixora",
        "animation",
        "visual storytelling",
        "explainer",
        "documentary",
        "code animation",
        niche.lower().strip(),
        preset_id.replace("_", " ").strip(),
    ]
    # Enforce YouTube <= 500 char tags limit cleanly
    dedup_tags: List[str] = []
    total_len = 0
    for t in base_tags:
        clean = t.strip().lower()
        if not clean or clean in dedup_tags:
            continue
        add_len = len(clean) + (1 if dedup_tags else 0)
        if total_len + add_len <= 500:
            dedup_tags.append(clean)
            total_len += add_len

    description = (
        f"{title}\n\n"
        "Created with EraTrace by Flixora — open-source, locally rendered visual storytelling.\n\n"
        "Chapters:\n"
        + "\n".join(chapters)
        + "\n\n"
        "Notes & Disclosures:\n"
        "- Review factual claims against cited sources before publishing.\n"
        "- Check YouTube's Altered/Synthetic Content disclosure setting if applicable.\n"
        "- Verify rights for any external music or voice recordings.\n"
    )

    hashtags = ["#EraTrace", "#Animation", "#Storytelling", "#Explainer", "#Flixora"]
    return {
        "title_options": titles,
        "description": description,
        "chapters": chapters,
        "hashtags": hashtags,
        "tags": dedup_tags,
        "tags_csv": ",".join(dedup_tags),
        "tags_char_count": len(",".join(dedup_tags)),
        "disclosure_checklist": [
            "Confirm factual citations in project.json -> facts.",
            "Declare altered/synthetic media in YouTube Studio if realistic synthetic media is used.",
            "Confirm license rights for user-supplied narration or music.",
            "Verify thumbnail represents the actual video honestly.",
        ],
    }


def extract_thumbnail(video_path: str, out_png: str, timestamp_s: float = 1.0) -> Optional[str]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not os.path.exists(video_path):
        return None
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        f"{max(0.0, timestamp_s):.2f}",
        "-i",
        video_path,
        "-frames:v",
        "1",
        out_png,
    ]
    res = subprocess.run(cmd, capture_output=True, shell=False)
    return out_png if res.returncode == 0 and os.path.exists(out_png) else None
