"""Procedural SFX/foley synthesizer, speech envelope/lip-sync analyzer, and audio mixer.

100% free & local:
- Synthesizes original foley in pure Python/NumPy (optional SciPy filtering).
- Preserves user-supplied licensed narration untouched locally.
- Supports optional offline eSpeak NG draft speech when installed.
- Background music is strictly optional (OFF by default).
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import wave
from typing import Dict, List, Optional, Tuple

import numpy as np


SAMPLE_RATE = 44100


def _write_wav(path: str, samples: np.ndarray, sample_rate: int = SAMPLE_RATE) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return path


def _moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    win = max(1, int(win))
    kernel = np.ones(win, dtype=np.float32) / float(win)
    return np.convolve(x, kernel, mode="same")


def synthesize_sfx(name: str, duration_s: float = 0.6, sample_rate: int = SAMPLE_RATE, seed: int = 42) -> np.ndarray:
    """Synthesize clean original procedural sound effects in pure NumPy."""
    rng = np.random.default_rng(seed)
    n = max(64, int(duration_s * sample_rate))
    t = np.linspace(0.0, duration_s, n, endpoint=False, dtype=np.float32)
    kind = (name or "chime").lower().strip()

    if kind == "whoosh":
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        env = np.sin(np.pi * t / max(1e-4, duration_s)) ** 1.6
        # Time-varying smoothing via blend of narrow/wide moving averages
        low = _moving_avg(noise, 18)
        high = noise - _moving_avg(noise, 5)
        sweep = np.sin(np.pi * t / max(1e-4, duration_s))
        sig = (low * (1.0 - sweep) + high * sweep * 0.6) * env * 0.85
    elif kind == "paper_rustle":
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        hp = noise - _moving_avg(noise, 4)
        bursts = np.maximum(0.0, np.sin(t * 28.0) * np.cos(t * 11.0)) ** 2
        env = np.exp(-t * 3.8)
        sig = hp * (0.25 + 0.9 * bursts) * env * 0.7
    elif kind == "footstep":
        thump = np.sin(2.0 * np.pi * (95.0 * np.exp(-t * 18.0)) * t) * np.exp(-t * 26.0)
        grit = (rng.normal(0.0, 1.0, n).astype(np.float32)) * np.exp(-t * 32.0) * 0.25
        sig = (thump * 0.7 + _moving_avg(grit, 3)) * 0.85
    elif kind == "rain_ambience":
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        bed = _moving_avg(noise, 6) * 0.22
        drops = np.zeros(n, dtype=np.float32)
        drop_count = max(3, int(duration_s * 14))
        for idx in rng.integers(0, max(1, n - 40), size=drop_count):
            drops[idx : idx + 25] += rng.uniform(0.1, 0.35) * np.exp(-np.linspace(0, 3, 25))
        sig = bed + drops * 0.45
    elif kind == "wind_ambience":
        noise = rng.normal(0.0, 1.0, n).astype(np.float32)
        bed = _moving_avg(noise, 48) * (0.35 + 0.25 * np.sin(2.0 * np.pi * 0.25 * t))
        sig = bed * 1.6
    elif kind == "impact":
        freq = 140.0 * np.exp(-t * 12.0) + 38.0
        body = np.sin(2.0 * np.pi * np.cumsum(freq) / sample_rate) * np.exp(-t * 8.5)
        crack = rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 45.0) * 0.4
        sig = (body * 0.85 + crack) * 0.9
    elif kind == "riser":
        p = t / max(1e-4, duration_s)
        freq = 110.0 + 620.0 * (p ** 2)
        tone = np.sin(2.0 * np.pi * np.cumsum(freq) / sample_rate) * 0.35
        air = _moving_avg(rng.normal(0.0, 1.0, n).astype(np.float32), 6) * p * 0.45
        sig = (tone + air) * (p ** 1.3) * np.sin(np.pi * np.minimum(1.0, p * 1.02))
    elif kind == "heartbeat":
        beat_period = 0.85
        phase = t % beat_period
        p1 = np.exp(-((phase - 0.08) / 0.045) ** 2)
        p2 = 0.65 * np.exp(-((phase - 0.26) / 0.040) ** 2)
        carrier = np.sin(2.0 * np.pi * 52.0 * t)
        sig = carrier * (p1 + p2) * 0.9
    else:  # chime
        sig = (
            0.55 * np.sin(2.0 * np.pi * 523.25 * t) * np.exp(-t * 4.5)
            + 0.30 * np.sin(2.0 * np.pi * 783.99 * t) * np.exp(-t * 6.0)
            + 0.15 * np.sin(2.0 * np.pi * 1046.5 * t) * np.exp(-t * 8.0)
        )
    peak = float(np.max(np.abs(sig))) if sig.size else 0.0
    if peak > 0.95:
        sig = sig * (0.9 / peak)
    return sig.astype(np.float32)


def save_sfx_wav(name: str, out_path: str, duration_s: float = 0.6, seed: int = 42) -> str:
    return _write_wav(out_path, synthesize_sfx(name, duration_s=duration_s, seed=seed))


def synthesize_espeak_draft(text: str, out_wav: str, voice: str = "en", speed_wpm: int = 150) -> Optional[str]:
    """Generate offline draft TTS using eSpeak NG if installed (shell=False)."""
    espeak = shutil.which("espeak-ng")
    if not espeak or not text.strip():
        return None
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    cmd = [espeak, "-v", voice, "-s", str(int(speed_wpm)), "-w", out_wav, text.strip()]
    res = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    return out_wav if res.returncode == 0 and os.path.exists(out_wav) else None


def load_audio_mono(path: str, target_sr: int = SAMPLE_RATE) -> Tuple[np.ndarray, int]:
    """Load wav directly or decode any audio format via ffmpeg into float32 mono."""
    if path.lower().endswith(".wav"):
        try:
            with wave.open(path, "rb") as wf:
                sr = wf.getframerate()
                ch = wf.getnchannels()
                sw = wf.getsampwidth()
                raw = wf.readframes(wf.getnframes())
            if sw == 2:
                data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
                if ch > 1:
                    data = data.reshape(-1, ch).mean(axis=1)
                if sr == target_sr:
                    return data, target_sr
        except Exception:
            pass

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to decode non-WAV or mismatched sample-rate audio.")
    res = subprocess.run(
        [
            ffmpeg,
            "-i",
            path,
            "-f",
            "f32le",
            "-acodec",
            "pcm_f32le",
            "-ac",
            "1",
            "-ar",
            str(target_sr),
            "-",
        ],
        capture_output=True,
        shell=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Failed to decode audio '{path}': {res.stderr.decode(errors='ignore')[:200]}")
    return np.frombuffer(res.stdout, dtype="<f4").copy(), target_sr


def compute_lipsync_curve(
    samples: np.ndarray,
    sample_rate: int,
    fps: int,
    total_frames: int,
) -> List[Dict[str, float]]:
    """Compute smoothed per-frame lip openness, width, and viseme from speech energy + ZCR."""
    if total_frames <= 0:
        return []
    win = max(1, int(sample_rate / max(1, fps)))
    raw_open: List[float] = []
    raw_zcr: List[float] = []

    for i in range(total_frames):
        s0 = i * win
        s1 = min(len(samples), s0 + win)
        if s0 >= len(samples) or s1 <= s0:
            raw_open.append(0.0)
            raw_zcr.append(0.0)
            continue
        seg = samples[s0:s1]
        rms = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        zcr = float(np.mean(np.abs(np.diff(np.signbit(seg))).astype(np.float32))) if len(seg) > 1 else 0.0
        raw_open.append(rms)
        raw_zcr.append(zcr)

    peak = max(raw_open) if raw_open else 0.0
    norm_open = [0.0 if peak < 1e-4 else min(1.0, max(0.0, (v / peak - 0.08) / 0.72)) for v in raw_open]

    out: List[Dict[str, float]] = []
    smooth = 0.0
    for o, z in zip(norm_open, raw_zcr):
        # Natural faster attack, softer release
        alpha = 0.58 if o > smooth else 0.34
        smooth = smooth + alpha * (o - smooth)
        wide = max(0.2, min(0.95, 0.35 + 1.4 * z))
        if smooth < 0.12:
            viseme = "closed"
        elif smooth < 0.35:
            viseme = "narrow" if z > 0.12 else "mid"
        elif smooth < 0.68:
            viseme = "mid"
        else:
            viseme = "wide" if wide > 0.62 else "open"
        out.append({"open": round(smooth, 3), "wide": round(wide, 3), "viseme": viseme})
    return out


def mix_audio_tracks(
    out_wav: str,
    total_duration_s: float,
    voice_path: Optional[str] = None,
    bgm_path: Optional[str] = None,
    bgm_gain: float = 0.15,
    sfx_events: Optional[List[Tuple[float, str, float, float]]] = None,
    sample_rate: int = SAMPLE_RATE,
) -> str:
    """Mix optional voice, optional SFX events, and optional licensed BGM into a clean WAV.

    Works cleanly with NO voice and NO background music (renders valid silent track).
    Each sfx_event is (start_sec, sfx_name, duration_s, gain).
    """
    n_total = max(1, int(math.ceil(total_duration_s * sample_rate)))
    mix = np.zeros(n_total, dtype=np.float32)

    if voice_path and os.path.exists(voice_path):
        voice, _ = load_audio_mono(voice_path, sample_rate)
        take = min(len(voice), n_total)
        mix[:take] += voice[:take] * 0.96

    if sfx_events:
        for idx, (start_s, sfx_name, dur_s, gain) in enumerate(sfx_events):
            if start_s >= total_duration_s:
                continue
            sig = synthesize_sfx(sfx_name, duration_s=dur_s, sample_rate=sample_rate, seed=100 + idx)
            i0 = max(0, int(start_s * sample_rate))
            i1 = min(n_total, i0 + len(sig))
            if i1 > i0:
                mix[i0:i1] += sig[: i1 - i0] * float(gain)

    if bgm_path and os.path.exists(bgm_path):
        bgm, _ = load_audio_mono(bgm_path, sample_rate)
        if len(bgm) > 0:
            reps = int(math.ceil(n_total / len(bgm)))
            looped = np.tile(bgm, reps)[:n_total]
            fade = min(int(sample_rate * 1.2), n_total // 4)
            if fade > 0:
                looped[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
            mix += looped * float(bgm_gain)

    peak = float(np.max(np.abs(mix))) if mix.size else 0.0
    if peak > 0.96:
        mix *= 0.92 / peak
    return _write_wav(out_wav, mix, sample_rate)
