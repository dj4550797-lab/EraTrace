# Contributing to EraTrace

Thank you for helping improve EraTrace (by Flixora). Every contribution must preserve our core commitments: **strictly free local rendering**, **original assets**, **honest metrics**, and **cross-agent portability**.

## Core Rules

1. **No Paid APIs or Mandatory Keys:** Do not add required external image/video/voice APIs, cloud services, or automatic paid fallbacks.
2. **Original Work Only:** All code, visual presets, rigs, character designs, sample scripts, and branding must be independently authored or permissively licensed with proper attribution preserved in `THIRD_PARTY_NOTICES.md`.
3. **Never Fabricate Counts or Benchmarks:** Only mark a preset as `render_verified` after rendering it and passing QA checks. Never commit fake screenshots, mock badges, or untested performance claims.
4. **Keep Private Research Out:** Do not commit third-party private downloads, scraped videos, or unverified third-party skill packages.
5. **Respect `PLAN_ONLY`:** Any workflow change must guarantee zero media rendering occurs when `mode == "PLAN_ONLY"`.

## Adding a Visual Preset

1. Add the preset entry under `presets/categories/<category>.json` matching `presets/schema.json`.
2. Wire any new rendering behavior into `eratrace/renderer/`.
3. Rebuild the catalog index: `python3 -m eratrace catalog --rebuild`
4. Render a real preview frame: `python3 -m eratrace preview --preset <id> --out /tmp/check.png`
5. Visually inspect the result for clipping, contrast, limb continuity, and safe margins.
6. Run `pytest` and ensure all tests pass before opening a pull request.

## Code Style & Testing

- Python 3.10+ with clear type hints and minimal dependencies.
- Invoke external tools (`ffmpeg`, `ffprobe`, `espeak-ng`) via argument lists (`shell=False`).
- Run `pytest -q` before submitting changes.
