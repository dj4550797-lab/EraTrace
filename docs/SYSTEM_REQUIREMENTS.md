# System Requirements & Verified Environment

## Minimum (PLAN_ONLY Mode)
- Any agent host that can read Markdown (`SKILL.md`).
- Zero local binaries or GPU required.

## Recommended (PREVIEW & FULL_RENDER CPU Mode)
- **OS:** Linux (Ubuntu 22.04/24.04), macOS, or Windows via WSL2.
- **Python:** 3.10+ (tested on Python 3.12.16).
- **CPU / RAM:** 2+ cores, 4 GB RAM for 480p–720p; 4+ cores, 8+ GB RAM for 1080p CPU encoding.
- **Disk:** Allow ample free space for scene chunk caches on 10–30+ minute documentaries.
- **Required Rendering Tools:** `ffmpeg`, `ffprobe`, `Pillow`, `numpy`.
- **Strongly Recommended:** `pycairo` (`libcairo2-dev`), `libraqm` (for Devanagari/complex script shaping), `scipy`, `espeak-ng` (optional offline draft TTS).
- **GPU / Paid APIs:** **Not required.**

## Tested Reference Environment (Actual Verification Run)
- **Host:** Linux `x86_64`, 4 vCPUs, 15.64 GB RAM, Python 3.12.16
- **FFmpeg:** 6.1.1-3ubuntu5 (`libx264`, `aac`, `yuv420p`)
- **eSpeak NG:** 1.51
- **Pillow:** `libraqm=True`, `freetype2=True`
- **Verified Sample:** `examples/short_story.json` (`360×640 @ 12 fps`, 3 scenes, 7.25s, eSpeak NG voice + procedural SFX + transitions + QA contact sheet) encoded cleanly with zero blank frames and `0.15s` A/V delta.

> Long-form duration support (30m–120m+) is architected via flat-RAM chunked streaming and SHA-256 checkpoints, **not** assumed benchmarked at 4K on CPU. Always run `python3 -m eratrace plan` first to inspect frame count and disk estimates for your host.
