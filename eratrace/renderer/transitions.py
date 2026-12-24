"""Procedural scene transitions (crossfade, paper tear, iris, wipe, whip pan, ink bleed)."""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw


def apply_transition(prev_img: Image.Image, next_img: Image.Image, kind: str, t: float) -> Image.Image:
    """Blend prev_img -> next_img at progress t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    k = (kind or "crossfade").lower().strip()
    w, h = next_img.size
    if prev_img.size != next_img.size:
        prev_img = prev_img.resize((w, h), Image.Resampling.BILINEAR)

    if k == "cut":
        return next_img if t >= 0.5 else prev_img

    if k == "crossfade":
        return Image.blend(prev_img, next_img, t)

    if k == "wipe":
        out = prev_img.copy()
        split = int(w * (t * t * (3 - 2 * t)))
        if split > 0:
            out.paste(next_img.crop((0, 0, split, h)), (0, 0))
        return out

    if k == "whip_pan":
        e = t * t * (3 - 2 * t)
        shift = int(w * e)
        out = Image.new("RGB", (w, h), (10, 12, 18))
        out.paste(prev_img, (-shift, 0))
        out.paste(next_img, (w - shift, 0))
        # Subtle horizontal directional smear near mid-transition
        arr = np.asarray(out, dtype=np.float32)
        strength = math.sin(t * math.pi)
        if strength > 0.2:
            smear = 0.5 * arr + 0.25 * np.roll(arr, 6, axis=1) + 0.25 * np.roll(arr, -6, axis=1)
            arr = arr * (1.0 - 0.6 * strength) + smear * (0.6 * strength)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    if k == "paper_tear":
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        edge_x = int((w + 60) * (t * t * (3 - 2 * t))) - 30
        pts = [(0, 0)]
        steps = 18
        for i in range(steps + 1):
            yy = int(i * h / steps)
            jag = int(math.sin(i * 2.3 + t * 5.0) * 16 + math.cos(i * 5.1) * 9)
            pts.append((edge_x + jag, yy))
        pts.append((0, h))
        d.polygon(pts, fill=255)
        out = prev_img.copy()
        out.paste(next_img, (0, 0), mask)
        # Cream paper edge highlight
        ed = ImageDraw.Draw(out)
        ed.line(pts[1:-1], fill=(247, 238, 220), width=5)
        return out

    if k == "iris":
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        max_r = math.hypot(w / 2.0, h / 2.0) * 1.05
        r = max_r * (t ** 1.3)
        d.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=255)
        return Image.composite(next_img, prev_img, mask)

    if k == "ink_bleed":
        a = np.asarray(prev_img, dtype=np.float32)
        b = np.asarray(next_img, dtype=np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        wave = (
            np.sin(xx * 0.025) * np.cos(yy * 0.03) * 0.14
            + np.sin((xx + yy) * 0.015) * 0.10
        )
        dist = np.sqrt(((xx / max(1, w) - 0.5) ** 2) + ((yy / max(1, h) - 0.5) ** 2)) + wave
        thr = t * 1.05
        alpha = np.clip((thr - dist + 0.12) / 0.16, 0.0, 1.0)[:, :, None]
        # Dark ink ring on the bleed frontier
        ring = np.exp(-((dist - thr) / 0.035) ** 2)[:, :, None] * 0.55 * math.sin(t * math.pi)
        out = (a * (1.0 - alpha) + b * alpha) * (1.0 - ring)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    return Image.blend(prev_img, next_img, t)
