# Changelog

All notable changes to EraTrace are documented in this file. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning.

## [1.0.0] - 2026-12-24

### Added
- **Universal Agent Skill Package (`SKILL.md` & `.agents/skills/eratrace/SKILL.md`)** following the Agent Skills open specification with progressive-disclosure `references/` documentation.
- **Portable Cross-Agent Installer** (`installers/install.py`) supporting Google Antigravity, Gemini CLI, OpenAI Codex, Claude Code, Cursor, ChatGPT instruction packs, and generic Agent Skills hosts.
- **Runtime Capability Detector** (`eratrace/capabilities.py`) probing CPU, RAM, disk, FFmpeg/ffprobe, Cairo/pycairo, Pillow/RAQM, NumPy, SciPy, eSpeak NG, Node.js, and Playwright before production begins.
- **Channel Intelligence Module** (`eratrace/channel.py`) with structured onboarding, channel audit template, anti-fabrication guards, evidence-based topic scoring, duplicate-history log (`topics.jsonl`), and 10/10/10 topic opportunity scaffolding.
- **Production Director & Cinema Grammar** (`eratrace/director.py`, `eratrace/camera.py`) with 24 programmatic camera moves, shot continuity contracts, persistent character/prop state, and duration budget validation (Shorts, 5–10m, 30m documentary, long-form feature).
- **2D Skeletal Rig & Analytic IK Engine** (`eratrace/rig.py`) with 2-bone inverse kinematics, limb length invariants, walk/run/action cycles, secondary spring motion, facial emotion rig, blinking, and lip-sync driving.
- **Strict Free Local Rendering Engines** (`eratrace/renderer/`):
  - `cairo_engine.py` — 2D vector, cartoon, paper cutout, ink, stickman, whiteboard, horror, scientific visualization, animated maps, motion graphics, historical reconstruction, anime-inspired, and hybrid rendering.
  - `pixel_engine.py` — true pixel-art raster buffer engine with palette control, dithering, and action FX.
  - `projection3d.py` — pure-CPU 2.5D/3D/isometric procedural projection engine with lighting, shadows, fog, and ink outlines.
  - `transitions.py` — 7 procedural transitions (paper tear, iris, whip pan, ink bleed, wipe, match fade, crossfade).
- **Visual Preset Library** (`presets/`) covering all 19 required categories with schema validation and honest status tracking (executable vs. render-verified vs. roadmap target).
- **Procedural Audio & Foley Synthesizer** (`eratrace/audio.py`) creating whooshes, footsteps, rain, wind, paper rustles, impacts, chimes, and risers in pure Python/NumPy with speech-envelope/spectral lip-sync and optional user audio or offline eSpeak NG draft TTS.
- **Subtitle & Overlay Caption Engine** (`eratrace/subtitles.py`) supporting SRT, VTT, ASS export, word/phrase timing, safe-margin wrapping, and Latin/Devanagari rendering.
- **Long-Form Production Pipeline** (`eratrace/renderer/pipeline.py`, `eratrace/state.py`) with explicit `PLAN_ONLY`, `PREVIEW`, and `FULL_RENDER` modes, scene-wise chunking, SHA-256 caching, atomic checkpoints, bounded retries, and crash resume.
- **Quality Inspection & SEO Pack** (`eratrace/qa.py`, `eratrace/seo.py`) generating real contact sheets, FFprobe decode/sync checks, blank/freeze detection, IK/clipping/overflow audits, timestamps, tags (<= 500 chars), and thumbnail extraction.
- **Automated Test Suite** (`tests/`) covering capabilities, schema, IK, camera, audio/lip-sync, subtitles, `PLAN_ONLY` enforcement, retry/resume, continuity, cross-agent install, and license compliance.
- **Original EraTrace Brand Assets** (`assets/brand/`) generated procedurally for Flixora.
