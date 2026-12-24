# EraTrace Architecture (by Flixora)

EraTrace separates **agent-facing creative direction** (`SKILL.md` + `references/`) from **deterministic local studio execution** (`eratrace/` + `presets/`).

```mermaid
flowchart TD
    U["Creator Conversation (Mobile or Desktop)"] --> S["SKILL.md / .agents/skills/eratrace/SKILL.md"]
    S --> D["Capability Detector (eratrace/capabilities.py)"]
    D -->|"Missing tools"| PO["PLAN_ONLY Mode (Zero Rendering)"]
    D -->|"Tools present"| CI["Channel Intelligence & Topics (eratrace/channel.py)"]
    CI --> PD["Production Director (eratrace/director.py)"]
    PD --> CAT["Preset Catalog & Original Cast (presets/)"]
    PD --> ST["Persistent State & Checkpoints (eratrace/state.py)"]
    PD --> CAM["24-Move Camera Engine (eratrace/camera.py)"]
    PD --> RIG["2-Bone IK Skeletal Rig & Emotions (eratrace/rig.py)"]
    PD --> REN["Chunked Multi-Engine Pipeline (eratrace/renderer/pipeline.py)"]
    REN --> E1["Cairo 2D Engine"]
    REN --> E2["Pixel Art Engine"]
    REN --> E3["Pure-CPU 3D/2.5D Engine"]
    REN --> AUD["Procedural Audio & Lip-Sync (eratrace/audio.py)"]
    REN --> SUB["Subtitles SRT/VTT/ASS (eratrace/subtitles.py)"]
    E1 & E2 & E3 & AUD --> FF["FFmpeg Concat & AAC Mux"]
    FF --> QA["QA Suite & Contact Sheet (eratrace/qa.py)"]
    QA --> SEO["YouTube SEO & Thumbnail (eratrace/seo.py)"]
```

## Module Responsibilities

| Module | Purpose |
| --- | --- |
| `eratrace/capabilities.py` | Probes OS, CPU, RAM, disk, FFmpeg/ffprobe, Cairo, NumPy, SciPy, Pillow/RAQM, eSpeak NG, Node, Chrome, and system fonts. |
| `eratrace/state.py` | Atomic JSON checkpointing (`project_state.json`), SHA-256 content-addressed chunk caching, and crash recovery. |
| `eratrace/channel.py` | Onboarding profile, strictly factual channel audit, anti-fabrication guards, 0–100 rubric scoring, 10/10/10 topic menu, `topics.jsonl` history. |
| `eratrace/director.py` | Duration tiers (`short`, `standard`, `documentary`, `feature`), honest heuristic budget estimator, schema/continuity validation, project scaffolding. |
| `eratrace/camera.py` | 24 programmatic cinematic camera moves with easing curves, parallax, FOV hints, and bounds/clipping verification. |
| `eratrace/rig.py` | Hierarchical 2D skeleton, law-of-cosines 2-bone analytic IK with reach clamping, 13 actions, facial emotion rig, blinking, scarf ribbon physics, limb-length verification. |
| `eratrace/audio.py` | 9 procedural NumPy SFX/foley generators, offline `espeak-ng` draft wrapper, speech-energy + ZCR lip-sync analyzer, and optional BGM/voice mixer. |
| `eratrace/subtitles.py` | Word-wrapped safe-margin caption engine, overflow detection, monotonic cue validation, SRT/VTT/ASS export. |
| `eratrace/presets.py` | 19-category catalog loader/compiler tracking `implemented_executable` vs. `render_verified` vs. `roadmap_target`. |
| `eratrace/renderer/cairo_engine.py` | Vector 2D, cartoon, paper cutout, ink, archive documentary, stickman, horror, sci-viz, maps, motion graphics, whiteboard, stop motion, environments, historical, anime-inspired, and hybrid rendering. |
| `eratrace/renderer/pixel_engine.py` | Virtual pixel buffer with ordered Bayer dithering, neon/meadow motifs, and quantized IK sprites. |
| `eratrace/renderer/projection3d.py` | Pure-CPU perspective & isometric 3D world projection with Lambert lighting, depth fog, ink outlines, and embedded 2D cast cards. |
| `eratrace/renderer/transitions.py` | 7 transitions: `crossfade`, `paper_tear`, `iris`, `wipe`, `whip_pan`, `ink_bleed`, `cut`. |
| `eratrace/renderer/pipeline.py` | Enforces `PLAN_ONLY`, `PREVIEW`, `FULL_RENDER`, pipes raw RGB frames straight to FFmpeg stdin (flat RAM), retries failed encodes, and supports `--resume`. |
| `eratrace/qa.py` | FFprobe container/stream decode, A/V sync delta, blank-frame check, 8-frame contact sheet, IK invariant check, continuity & subtitle validation. |
| `eratrace/seo.py` | 5 title options, chaptered description from real timings, tags ≤ 500 chars, disclosure checklist, and FFmpeg thumbnail extraction. |
| `eratrace/brand.py` | Procedural EraTrace SVG/PNG logo, icon, and banner generator. |
