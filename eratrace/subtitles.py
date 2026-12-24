"""Subtitle & overlay caption timing, wrapping, overflow checks, and SRT/VTT/ASS export."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class CaptionCue:
    index: int
    start_s: float
    end_s: float
    text: str
    speaker: str = ""


def build_cues_from_scenes(scenes: List[Dict], scene_timings: List[Dict]) -> List[CaptionCue]:
    """Generate monotonic non-overlapping caption cues matching actual scene timing."""
    cues: List[CaptionCue] = []
    cursor = 0.0
    idx = 1
    for sc, tm in zip(scenes, scene_timings):
        text = (sc.get("caption") or sc.get("text") or "").strip()
        start = float(tm.get("start_s", cursor))
        dur = max(0.2, float(tm.get("duration_s", sc.get("duration_s", 3.0))))
        end = start + dur
        cursor = end
        if not text:
            continue
        words = text.split()
        # Group into crisp mobile-friendly chunks of 4–7 words for high readability
        chunk_size = 5 if len(words) > 7 else len(words)
        chunks = [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]
        seg_dur = dur / max(1, len(chunks))
        for j, ch in enumerate(chunks):
            cs = start + j * seg_dur
            ce = start + (j + 1) * seg_dur - 0.02
            if ce <= cs:
                ce = cs + 0.15
            cues.append(CaptionCue(index=idx, start_s=round(cs, 3), end_s=round(ce, 3), text=ch, speaker=sc.get("speaker", "")))
            idx += 1
    return cues


def wrap_caption_lines(
    text: str,
    max_width_px: int,
    measure_fn,
    max_lines: int = 2,
) -> Tuple[List[str], bool]:
    """Word-wrap text inside max_width_px. Returns (lines, overflowed)."""
    words = text.split()
    if not words:
        return ([], False)
    lines: List[str] = []
    cur = words[0]
    overflow = measure_fn(cur) > max_width_px
    for w in words[1:]:
        trial = f"{cur} {w}"
        if measure_fn(trial) <= max_width_px:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            if measure_fn(w) > max_width_px:
                overflow = True
    lines.append(cur)
    if len(lines) > max_lines:
        overflow = True
    return (lines, overflow)


def validate_cue_timings(cues: List[CaptionCue]) -> Dict:
    """Verify monotonic start/end timestamps and absence of overlaps."""
    issues: List[str] = []
    prev_end = -1e-6
    for c in cues:
        if c.end_s <= c.start_s:
            issues.append(f"cue {c.index}: end ({c.end_s}) <= start ({c.start_s})")
        if c.start_s < prev_end - 1e-3:
            issues.append(f"cue {c.index}: overlaps previous cue ({c.start_s} < {prev_end})")
        prev_end = c.end_s
    return {"ok": len(issues) == 0, "cue_count": len(cues), "issues": issues}


def _fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    hh, rem = divmod(ms, 3600000)
    mm, rem = divmod(rem, 60000)
    ss, ms = divmod(rem, 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def _fmt_vtt(sec: float) -> str:
    return _fmt_srt(sec).replace(",", ".")


def _fmt_ass(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    hh, rem = divmod(cs, 360000)
    mm, rem = divmod(rem, 6000)
    ss, cs = divmod(rem, 100)
    return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"


def export_srt(cues: List[CaptionCue], path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    blocks = [f"{c.index}\n{_fmt_srt(c.start_s)} --> {_fmt_srt(c.end_s)}\n{c.text}\n" for c in cues]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(blocks))
    return path


def export_vtt(cues: List[CaptionCue], path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    lines = ["WEBVTT\n"]
    for c in cues:
        lines.append(f"{_fmt_vtt(c.start_s)} --> {_fmt_vtt(c.end_s)}\n{c.text}\n")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path


def export_ass(cues: List[CaptionCue], path: str, width: int = 1080, height: int = 1920, font_name: str = "DejaVu Sans") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    font_size = max(28, int(min(width, height) * 0.055))
    margin_v = int(height * 0.16)
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{font_name},{font_size},&H0038D4FF,&H00FFFFFF,&H0010141A,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,{margin_v},1\n"
        "\n[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = [
        f"Dialogue: 0,{_fmt_ass(c.start_s)},{_fmt_ass(c.end_s)},Default,{c.speaker},0,0,0,,{c.text.replace(chr(10), ' ')}"
        for c in cues
    ]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(header + "\n".join(events) + "\n")
    return path
