# System Requirements & Measured Benchmarks

## Minimum (`PLAN_ONLY` Mode)
- Any Agent Skills compatible host able to read Markdown (`SKILL.md`). Zero local binaries or GPU required.

## Recommended (`PREVIEW` & `FULL_RENDER` CPU Mode)
- **OS:** Linux (Ubuntu 22.04/24.04), macOS, or Windows via WSL2.
- **Python:** 3.10+ (verified on Python 3.12.16).
- **CPU / RAM:** 2+ cores, 4 GB RAM (480p–720p); 4+ cores, 8+ GB RAM (1080p CPU).
- **Required for core rendering:** `ffmpeg`, `ffprobe`, `Pillow`, `numpy`.
- **Recommended:** `pycairo` (`libcairo2-dev`), `libraqm`, `scipy`, `espeak-ng` (offline draft TTS + IPA phonemes).
- **Optional (for Three.js WebGL2 3D Engine):** Node.js + `three@0.188.0` (MIT) + Chromium/Playwright. Pure-CPU fallback remains built in (`projection3d.py`).

## Verified Benchmark Host & Measured Runs
- **Host:** Linux `x86_64`, 4 vCPUs, 15.64 GB RAM, CPU-only (SwiftShader software WebGL2), FFmpeg 6.1.1, eSpeak NG 1.51, Pillow (`libraqm=True`).

| Benchmark | Resolution / FPS | Duration | Frames | Wall Time | Size | A/V Δ | Blank |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mid-Century 2D | `1920×1080 @ 24 fps` | 15.0 s | 360 | 75.5 s | 3.33 MB | 0.0 s | 0 |
| Paper-Cutout v2 | `1920×1080 @ 24 fps` | 15.0 s | 360 | 87.3 s | 3.70 MB | 0.0 s | 0 |
| Stylized 3D (Three.js) | `1920×1080 @ 8 fps` | 15.0 s | 120 | 217.6 s | 4.76 MB | 0.0 s | 0 |
| Documentary Atlas | `1280×720 @ 12 fps` | 180.0 s (3:00) | 2,160 | 160.0 s | 16.88 MB | 0.0 s | 0 |
