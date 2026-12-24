"""Phoneme-based lip-sync analyzer using local eSpeak NG IPA + audio energy alignment.

100% free & offline:
- Extracts real IPA phoneme sequences via `espeak-ng -q -x --ipa=3` when installed.
- Falls back cleanly to a deterministic grapheme-to-phoneme mapper when offline without eSpeak.
- Maps phonemes to 10 animation-standard visemes (Preston Blair style):
    REST, MBP, FV, TH, L, SZ, EE, EH, AH, OH, OO
- Aligns phonemes strictly onto real speech-active energy segments so mouths close
  naturally during pauses and snap cleanly on bilabial closures (M/B/P) and wide vowels.
"""

from __future__ import annotations

import math
import shutil
import subprocess
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np


# Exact animation mouth shape metrics for every viseme
VISEME_SHAPES: Dict[str, Dict[str, float]] = {
    "REST": {"open": 0.00, "wide": 0.50, "round": 0.0, "teeth": 0.0, "tongue": 0.0},
    "MBP":  {"open": 0.03, "wide": 0.44, "round": 0.1, "teeth": 0.0, "tongue": 0.0},
    "FV":   {"open": 0.22, "wide": 0.56, "round": 0.0, "teeth": 0.85, "tongue": 0.0},
    "TH":   {"open": 0.28, "wide": 0.58, "round": 0.0, "teeth": 0.45, "tongue": 0.90},
    "L":    {"open": 0.36, "wide": 0.54, "round": 0.0, "teeth": 0.35, "tongue": 0.72},
    "SZ":   {"open": 0.24, "wide": 0.76, "round": 0.0, "teeth": 0.92, "tongue": 0.0},
    "EE":   {"open": 0.42, "wide": 0.92, "round": 0.0, "teeth": 0.72, "tongue": 0.15},
    "EH":   {"open": 0.58, "wide": 0.68, "round": 0.1, "teeth": 0.45, "tongue": 0.25},
    "AH":   {"open": 0.90, "wide": 0.62, "round": 0.15, "teeth": 0.35, "tongue": 0.20},
    "OH":   {"open": 0.72, "wide": 0.34, "round": 0.85, "teeth": 0.10, "tongue": 0.10},
    "OO":   {"open": 0.40, "wide": 0.22, "round": 1.00, "teeth": 0.0, "tongue": 0.0},
}

IPA_TO_VISEME: Dict[str, str] = {
    "m": "MBP", "b": "MBP", "p": "MBP",
    "f": "FV", "v": "FV",
    "θ": "TH", "ð": "TH",
    "l": "L", "n": "L", "d": "L", "t": "L", "ɹ": "L", "r": "L", "ɾ": "L", "ŋ": "L",
    "s": "SZ", "z": "SZ", "ʃ": "SZ", "ʒ": "SZ", "k": "SZ", "ɡ": "SZ", "g": "SZ", "h": "EH",
    "i": "EE", "ɪ": "EE", "e": "EE", "j": "EE",
    "ɛ": "EH", "ə": "EH", "ɜ": "EH",
    "ɑ": "AH", "a": "AH", "æ": "AH", "ʌ": "AH", "ɐ": "AH",
    "o": "OH", "ɔ": "OH", "ɒ": "OH",
    "u": "OO", "ʊ": "OO", "w": "OO",
}


def text_to_visemes(text: str, lang: str = "en") -> List[str]:
    """Convert text into an ordered viseme list using eSpeak NG IPA (offline) with rule fallback."""
    clean = (text or "").strip()
    if not clean:
        return ["REST"]

    ipa = ""
    espeak = shutil.which("espeak-ng")
    if espeak:
        try:
            res = subprocess.run(
                [espeak, "-v", lang.split("-")[0] or "en", "-q", "-x", "--ipa=3", clean],
                capture_output=True,
                text=True,
                timeout=6,
                shell=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                ipa = res.stdout.strip()
        except Exception:
            ipa = ""

    visemes: List[str] = []
    if ipa:
        for ch in ipa:
            if ch in ("ˈ", "ˌ", "ː", "\u200d", "'", ",", ".", "!", "?"):
                continue
            if ch.isspace():
                if visemes and visemes[-1] != "REST":
                    visemes.append("REST")
                continue
            v = IPA_TO_VISEME.get(ch)
            if v:
                # Avoid excessive identical consecutive vowel holds
                if not visemes or visemes[-1] != v or v in ("AH", "OH", "EE", "EH"):
                    visemes.append(v)
    else:
        # Clean grapheme-to-viseme fallback when eSpeak NG is unavailable
        low = clean.lower()
        i = 0
        while i < len(low):
            pair = low[i : i + 2]
            if pair in ("th",):
                visemes.append("TH"); i += 2; continue
            if pair in ("sh", "ch"):
                visemes.append("SZ"); i += 2; continue
            if pair in ("oo",):
                visemes.append("OO"); i += 2; continue
            if pair in ("ee", "ea"):
                visemes.append("EE"); i += 2; continue
            ch = low[i]
            if ch in "mbp":
                visemes.append("MBP")
            elif ch in "fv":
                visemes.append("FV")
            elif ch in "sztcdgjx":
                visemes.append("SZ")
            elif ch in "lnr":
                visemes.append("L")
            elif ch in "o":
                visemes.append("OH")
            elif ch in "uw":
                visemes.append("OO")
            elif ch in "iy":
                visemes.append("EE")
            elif ch in "e":
                visemes.append("EH")
            elif ch in "a":
                visemes.append("AH")
            elif ch.isspace() and visemes and visemes[-1] != "REST":
                visemes.append("REST")
            i += 1

    # Collapse trailing RESTs and guarantee non-empty
    out = [v for v in visemes if v]
    while len(out) > 1 and out[-1] == "REST":
        out.pop()
    return out or ["REST"]


def align_phonemes_to_audio(
    text: str,
    samples: Optional[np.ndarray],
    sample_rate: int,
    fps: int,
    total_frames: int,
    lang: str = "en",
) -> List[Dict[str, float]]:
    """Produce per-frame smooth phoneme viseme track aligned to real audio energy."""
    if total_frames <= 0:
        return []
    seq = [v for v in text_to_visemes(text, lang=lang) if v != "REST"] or ["EH"]

    if samples is not None and len(samples) > 0:
        win = max(1, int(sample_rate / max(1, fps)))
        rms_list: List[float] = []
        for i in range(total_frames):
            s0 = i * win
            s1 = min(len(samples), s0 + win)
            if s0 >= len(samples) or s1 <= s0:
                rms_list.append(0.0)
            else:
                seg = samples[s0:s1]
                rms_list.append(float(np.sqrt(np.mean(seg * seg) + 1e-12)))
        peak = max(rms_list) if rms_list else 0.0
        energies = [0.0 if peak < 1e-4 else min(1.0, v / peak) for v in rms_list]
    else:
        # Synthetic speech cadence when no audio waveform is present
        energies = []
        for i in range(total_frames):
            u = i / max(1, total_frames - 1)
            if u < 0.04 or u > 0.94:
                energies.append(0.0)
            else:
                env = 0.55 + 0.45 * math.sin(i * 0.48) * math.cos(i * 0.17)
                energies.append(max(0.0, min(1.0, env)))

    active_indices = [i for i, e in enumerate(energies) if e > 0.10]
    track: List[Dict[str, float]] = []
    cur_open = cur_wide = cur_round = cur_teeth = cur_tongue = 0.0

    active_pos = 0
    total_active = max(1, len(active_indices))
    active_set = set(active_indices)

    for i in range(total_frames):
        e = energies[i]
        if i in active_set and seq:
            p_idx = min(len(seq) - 1, int(active_pos * len(seq) / total_active))
            vis = seq[p_idx]
            active_pos += 1
            shp = VISEME_SHAPES[vis]
            # Scale vowel openness by speech energy while keeping consonant shapes crisp
            amp = 0.55 + 0.45 * e if vis in ("AH", "OH", "EE", "EH", "OO") else 0.75 + 0.25 * e
            t_open = shp["open"] * amp
            t_wide = shp["wide"]
            t_round = shp["round"]
            t_teeth = shp["teeth"]
            t_tongue = shp["tongue"]
        else:
            vis = "REST"
            t_open = t_round = t_teeth = t_tongue = 0.0
            t_wide = 0.50

        # Smooth anticipation/release so transitions feel organic, not jittery
        alpha = 0.62 if t_open > cur_open else 0.42
        cur_open += (t_open - cur_open) * alpha
        cur_wide += (t_wide - cur_wide) * 0.52
        cur_round += (t_round - cur_round) * 0.52
        cur_teeth += (t_teeth - cur_teeth) * 0.55
        cur_tongue += (t_tongue - cur_tongue) * 0.55

        track.append({
            "viseme": vis,
            "open": round(cur_open, 3),
            "wide": round(cur_wide, 3),
            "round": round(cur_round, 3),
            "teeth": round(cur_teeth, 3),
            "tongue": round(cur_tongue, 3),
        })
    return track
