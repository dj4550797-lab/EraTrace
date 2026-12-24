---
name: eratrace
description: >-
  Universal open-source AI video production studio skill by Flixora. Guides creators
  through channel intelligence, research, fact-checking, scripting, storyboarding,
  24 cinematic camera moves, 2D/2.5D/3D procedural animation, foley, lip-sync, subtitles,
  chunked long-form rendering, QA verification, and YouTube SEO — 100% free local engine
  with zero paid APIs, zero API keys, and zero telemetry.
license: MIT
compatibility: >-
  Antigravity workspace discovery entry. Delegates to the root EraTrace package
  (`SKILL.md`, `references/`, `eratrace/`). Works gracefully in PLAN_ONLY mode if
  local rendering tools are absent.
metadata:
  brand: Flixora
  product: EraTrace
  version: "1.0.0"
  entrypoint: "../../../SKILL.md"
---

# EraTrace — Antigravity Workspace Skill Entry

This is the Antigravity workspace discovery entrypoint for **EraTrace (by Flixora)**.

Read and follow the complete skill package at the repository root:
- Main instructions: [SKILL.md](../../../SKILL.md)
- Reference guides: [references/](../../../references/)
- Core studio engine CLI: `python3 -m eratrace` (from the repository root)

## Quick Activation Checklist

1. Run `python3 -m eratrace doctor` (if shell execution is available) to detect local CPU, RAM, disk, FFmpeg, Cairo, Pillow/RAQM, and eSpeak NG capabilities.
2. Load an existing `<project>/project_state.json` if the user is resuming a video; otherwise begin cleanly at **Stage 1: Channel Onboarding** or the earliest unanswered stage.
3. Explicitly confirm the production mode before running any render command: `PLAN_ONLY`, `PREVIEW`, or `FULL_RENDER`. **Never render in `PLAN_ONLY` mode.**
4. Enforce the strict free local engine policy: no paid APIs, no required API keys, no fabricated analytics/RPM/trending claims, and no unverified preset counts.
