"""FFmpeg post-production filtergraph pipeline (VHS, film grain, chromatic aberration, halation, slow-shutter)."""

from __future__ import annotations

import shutil
import subprocess
from typing import Optional


def apply_ffmpeg_fx(in_mp4: str, out_mp4: str, preset: str = "clean", crf: int = 21) -> Optional[str]:
    """Apply real FFmpeg cinematic or analog film FX using explicit argument lists (shell=False)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    filters = {
        "clean": "null",
        "film_35mm": "noise=alls=7:allf=t+u,eq=contrast=1.06:saturation=0.96,vignette=PI/5",
        "vhs_analog": "rgbashift=rh=-3:bh=3,noise=alls=14:allf=t,eq=saturation=0.88:contrast=1.08,vignette=PI/4",
        "noir_silver": "hue=s=0,eq=contrast=1.22:brightness=-0.02,noise=alls=10:allf=t,vignette=PI/3.5",
        "warm_cinema": "colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:bm=-0.03,eq=contrast=1.05,vignette=PI/5.2",
        "crt_bloom": "rgbashift=rh=-2:bh=2,eq=contrast=1.12:saturation=1.15,vignette=PI/4.2",
    }
    vf = filters.get(preset, "null")
    cmd = [
        ffmpeg, "-y", "-i", in_mp4,
        "-vf", vf,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", str(crf),
        "-c:a", "copy", "-movflags", "+faststart", out_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    return out_mp4 if res.returncode == 0 else None
