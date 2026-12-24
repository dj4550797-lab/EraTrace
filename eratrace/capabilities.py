"""Runtime capability detection for EraTrace.

Never assumes a host supports execution, rendering, audio synthesis, or shaping.
Probes the local environment honestly before starting production.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional


@dataclass
class Capabilities:
    os_name: str
    arch: str
    python_version: str
    cpu_count: int
    ram_total_gb: float
    ram_available_gb: float
    disk_free_gb: float
    ffmpeg: Optional[str] = None
    ffmpeg_version: Optional[str] = None
    ffprobe: Optional[str] = None
    espeak_ng: Optional[str] = None
    node: Optional[str] = None
    chrome: Optional[str] = None
    has_pillow: bool = False
    has_raqm: bool = False
    has_freetype: bool = False
    has_numpy: bool = False
    has_scipy: bool = False
    has_cairo: bool = False
    has_yaml: bool = False
    has_jsonschema: bool = False
    has_playwright: bool = False
    available_fonts: List[str] = field(default_factory=list)
    supported_modes: List[str] = field(default_factory=list)
    recommended_max_resolution: str = "none"
    missing_for_render: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


def _read_meminfo_gb() -> tuple[float, float]:
    meminfo = "/proc/meminfo"
    if not os.path.exists(meminfo):
        return (0.0, 0.0)
    total_kb = avail_kb = 0
    try:
        with open(meminfo, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    total_kb = int(line.split()[1])
                elif line.startswith("MemAvailable:"):
                    avail_kb = int(line.split()[1])
    except Exception:
        return (0.0, 0.0)
    return (round(total_kb / (1024 * 1024), 2), round(avail_kb / (1024 * 1024), 2))


def _check_module(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False


def _probe_ffmpeg_version(ffmpeg_path: str) -> Optional[str]:
    try:
        res = subprocess.run(
            [ffmpeg_path, "-version"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
        )
        if res.returncode == 0 and res.stdout:
            return res.stdout.splitlines()[0].strip()
    except Exception:
        pass
    return None


def find_system_fonts() -> Dict[str, str]:
    """Locate open-licensed fonts already present on the host system."""
    search_dirs = [
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/.local/share/fonts"),
        "/Library/Fonts",
        "/System/Library/Fonts",
        "C:\\Windows\\Fonts",
    ]
    candidates = {
        "sans_bold": [
            "NotoSans-Bold.ttf",
            "DejaVuSans-Bold.ttf",
            "LiberationSans-Bold.ttf",
            "FreeSansBold.ttf",
            "Arial Bold.ttf",
        ],
        "sans_regular": [
            "NotoSans-Regular.ttf",
            "DejaVuSans.ttf",
            "LiberationSans-Regular.ttf",
            "FreeSans.ttf",
            "Arial.ttf",
        ],
        "serif_bold": [
            "NotoSerif-Bold.ttf",
            "DejaVuSerif-Bold.ttf",
            "LiberationSerif-Bold.ttf",
            "FreeSerifBold.ttf",
        ],
        "mono": [
            "DejaVuSansMono-Bold.ttf",
            "DejaVuSansMono.ttf",
            "LiberationMono-Regular.ttf",
            "NotoSansMono-Regular.ttf",
        ],
        "devanagari": [
            "NotoSansDevanagari-Bold.ttf",
            "NotoSansDevanagari-Regular.ttf",
            "Lohit-Devanagari.ttf",
            "FreeSansBold.ttf",
            "FreeSans.ttf",
        ],
    }
    found: Dict[str, str] = {}
    index: Dict[str, str] = {}
    for base in search_dirs:
        if not os.path.isdir(base):
            continue
        for root, _, files in os.walk(base):
            for fn in files:
                if fn.lower().endswith((".ttf", ".otf")):
                    index.setdefault(fn, os.path.join(root, fn))
    for role, names in candidates.items():
        for nm in names:
            if nm in index:
                found[role] = index[nm]
                break
    return found


def detect_capabilities(target_dir: str = ".") -> Capabilities:
    """Detect all local tools, libraries, fonts, and compute resources."""
    total_gb, avail_gb = _read_meminfo_gb()
    try:
        disk_free_gb = round(shutil.disk_usage(target_dir).free / (1024 ** 3), 2)
    except Exception:
        disk_free_gb = 0.0

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    espeak_ng = shutil.which("espeak-ng")
    node = shutil.which("node")
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")

    has_pillow = _check_module("PIL")
    has_raqm = False
    has_freetype = False
    if has_pillow:
        try:
            from PIL import features

            has_raqm = bool(features.check("raqm"))
            has_freetype = bool(features.check("freetype2"))
        except Exception:
            pass

    has_numpy = _check_module("numpy")
    has_scipy = _check_module("scipy")
    has_cairo = _check_module("cairo")
    has_yaml = _check_module("yaml")
    has_jsonschema = _check_module("jsonschema")
    has_playwright = _check_module("playwright")

    fonts = find_system_fonts()
    missing: List[str] = []
    if not has_pillow:
        missing.append("Pillow")
    if not has_numpy:
        missing.append("numpy")
    if not ffmpeg:
        missing.append("ffmpeg")
    if not ffprobe:
        missing.append("ffprobe")

    notes: List[str] = []
    supported_modes = ["PLAN_ONLY"]
    if not missing:
        supported_modes.extend(["PREVIEW", "FULL_RENDER"])
    else:
        notes.append(
            "Rendering tools missing (" + ", ".join(missing) + "). Falling back to PLAN_ONLY mode."
        )

    if not has_cairo:
        notes.append("pycairo not installed; 2D vector scenes will use Pillow fallback or reduced fidelity.")
    if not has_scipy:
        notes.append("scipy not installed; procedural audio uses pure-NumPy synthesis fallback.")
    if not espeak_ng:
        notes.append("espeak-ng not installed; use user-supplied narration audio or silent captions.")
    if has_pillow and not has_raqm:
        notes.append("Pillow libraqm shaping unavailable; complex scripts (e.g., Devanagari) may mis-shape.")
    if "devanagari" not in fonts:
        notes.append("No Devanagari font detected locally.")

    cpu_count = os.cpu_count() or 1
    if missing:
        rec_res = "none"
    elif cpu_count >= 4 and total_gb >= 8:
        rec_res = "1080p (1920x1080 / 1080x1920 @ 24-30fps CPU)"
    elif cpu_count >= 2 and total_gb >= 4:
        rec_res = "720p (1280x720 / 720x1280 @ 24fps CPU)"
    else:
        rec_res = "480p (854x480 / 480x854 @ 15-24fps CPU)"

    return Capabilities(
        os_name=platform.system(),
        arch=platform.machine(),
        python_version=platform.python_version(),
        cpu_count=cpu_count,
        ram_total_gb=total_gb,
        ram_available_gb=avail_gb,
        disk_free_gb=disk_free_gb,
        ffmpeg=ffmpeg,
        ffmpeg_version=_probe_ffmpeg_version(ffmpeg) if ffmpeg else None,
        ffprobe=ffprobe,
        espeak_ng=espeak_ng,
        node=node,
        chrome=chrome,
        has_pillow=has_pillow,
        has_raqm=has_raqm,
        has_freetype=has_freetype,
        has_numpy=has_numpy,
        has_scipy=has_scipy,
        has_cairo=has_cairo,
        has_yaml=has_yaml,
        has_jsonschema=has_jsonschema,
        has_playwright=has_playwright,
        available_fonts=sorted(fonts.keys()),
        supported_modes=supported_modes,
        recommended_max_resolution=rec_res,
        missing_for_render=missing,
        notes=notes,
    )
