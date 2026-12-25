# EraTrace Built-In Native Visual Suites (5 Core Engines)

EraTrace ships **5 built-in native rendering suites** under `engines_upstream/` (plus 3 optional suites: Shorts, PixelFX, and Audio). Always check host readiness first:

```bash
python3 -m eratrace studio --check
# If any runtime npm dependency is missing (gitignored for license hygiene):
bash scripts/setup_runtime.sh
```

> **Quality rule:** When a user asks for a style belonging to one of these 5 suites, **run that suite's real native engine** (never substitute a simplified Cairo drawing). If a specific style fails due to a missing local asset, HDR map, or CPU software-WebGL timeout, report the exact reason honestly. All upstream MIT copyright and license notices remain preserved in `THIRD_PARTY_NOTICES.md` and inside each isolated suite directory.

## 1. EraTrace Explainer Suite
- **CLI engine:** `--engine upstream --style ev:<slug>`
- **Runtime dep:** `three@0.170.0` (Playwright Chromium + FFmpeg)
- **Verified status:** **127 / 132** pure-code (`119` live-captured); `5` styles contain embedded raster images (`casually-minimal-doodle`, `finance-diorama-3d`, `lemmino-noir-dossier`, `polity-year-morph`, `wealth-compounding`).
- **Custom stories (16:9 & 9:16 Shorts):** Import the native `ExplainerStage` + `motion.js` directly (`/core/runtime/stage.js`, `/core/runtime/motion.js`). Pass `?aspect=9:16&capture=1&hud=0` for `1080×1920` vertical YouTube Shorts or `?aspect=16:9` for landscape films, drive visuals deterministically via `st.start(t => ...)`, and mux `espeak-ng` narration + procedural SFX from `eratrace/audio.py` + burned-in safe-zone captions.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine upstream --style ev:3d-globe-network --duration 20 --out ev_globe.mp4
  python3 -m eratrace studio --list-upstream --pure-code-only
  ```

## 2. EraTrace Stickman Suite
- **CLI engine:** `--engine stickman_native`
- **Runtime dep:** `@napi-rs/canvas` + Playwright/FFmpeg
- **Verified status:** `showcase_40s` combines `b10-window` (20s) + `b5-causal-interruption` (10s) + `b5-mei-event-relay` (10s) with zero errors.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine stickman_native --style showcase_40s --width 960 --height 540 --fps 8 --out stickman_40s.mp4
  ```

## 3. EraTrace Motion Suite
- **CLI engine:** `--engine claude_anim`
- **Runtime deps:** `gsap` (installed at runtime, not redistributed in git) + `three@0.170.0`
- **Verified status:** **12 / 13** template styles verified as standalone MP4s: `kurzgesagt`, `anthropic`, `dan-koe`, `graph`, `minimalistic-graphics`, `ps2`, `map-route`, `low-poly`, `minecraft`, `breakdown`, `roblox`, `sims`. (`vox` requires an offline asset.)
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine claude_anim --style ps2 --duration 4 --width 540 --height 960 --fps 8 --out motion_ps2.mp4
  python3 -m eratrace studio --engine claude_anim --style showcase_40s --width 540 --height 960 --fps 8 --out motion_40s.mp4
  ```

## 4. EraTrace Cinema Suite
- **CLI engine:** `--engine upstream --style lo:<slug>`
- **Runtime dep:** `three@0.170.0` (Playwright Chromium + FFmpeg)
- **Verified status:** **87 / 98** pure-code (`41` live-captured); `8` need local image assets, `2` need HDR maps (`data-physical`, `teardown`), `1` has no HTML (`oscilloscope-math`).
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine upstream --style lo:bauhaus-shapes --duration 40 --out lo_bauhaus.mp4
  ```

## 5. EraTrace Cartoon Suite
- **CLI engine:** `--engine code_cartoon`
- **Runtime dep:** `three@0.159.0` (installed under `engines_upstream/_runtime/three159/`)
- **Verified status:** Continuous multi-style engine — **8 / 16** scenes verified fast on CPU (`comic`, `pixel`, `bauhaus`, `flow`, `ascii`, `lowpoly`, `drawing`, `end`); heavy raymarch/wobble scenes (`book`, `chrome`) require a hardware GPU.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine code_cartoon --style comic --duration 12 --width 540 --height 960 --fps 6 --out cartoon_comic.mp4
  ```

## Cross-Workspace Install & Path Resolution

`installers/install.py` makes all 5 suites work from **any** workspace:
- Default install writes `.eratrace_repo.json` pointing to this clone's `engines_upstream/`.
- Self-contained install (`--with-upstream`) copies all 5 core suites (~63 MB, excluding `_runtime/`, preserving every `LICENSE`).
- Full install (`--with-all-upstream`) also copies the 3 optional extra suites.
- Runtime setup (`--setup-runtime`) installs the optional runtime-only npm deps into `<suites_dir>/_runtime/`.
- Override anytime via `ERATRACE_UPSTREAM_DIR=/path/to/engines_upstream`.
