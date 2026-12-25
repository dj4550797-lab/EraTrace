# The 5 Named Core Upstream Visual Engines (Exact Native Output)

EraTrace isolates and integrates **5 MIT-licensed visual engines** under `engines_upstream/` (plus 3 optional suites: `claude-animated-shorts`, `pixelfx`, `earshot`). Always check host readiness first:

```bash
python3 -m eratrace studio --check
# If any runtime npm dependency is missing (gitignored for license hygiene):
bash scripts/setup_runtime.sh
# Or directly:
npm --prefix engines_upstream/_runtime install three@0.170.0 gsap @napi-rs/canvas
npm --prefix engines_upstream/_runtime/three159 install three@0.159.0
```

> **Hard rule:** When a user asks for a visual style belonging to one of these 5 repositories, **run that repository's real native engine** (never substitute a simplified Cairo drawing). If a specific style fails due to a missing local asset, Polyhaven HDR, or CPU SwiftShader timeout, report the exact reason honestly.

## 1. `explainer-video` (`doorlessai/explainer-video`, MIT)
- **Path:** `engines_upstream/explainer-video/`
- **CLI engine:** `--engine upstream --style ev:<slug>`
- **Runtime dep:** `three@0.170.0` (Playwright Chromium + FFmpeg)
- **Verified status:** **127 / 132** pure-code (`119` live-captured); `5` styles contain embedded raster images (`casually-minimal-doodle`, `finance-diorama-3d`, `lemmino-noir-dossier`, `polity-year-morph`, `wealth-compounding`).
- **Custom stories (16:9 & 9:16 Shorts):** Import the real native `ExplainerStage` + `motion.js` directly (`/core/runtime/stage.js`, `/core/runtime/motion.js`). Pass `?aspect=9:16&capture=1&hud=0` for `1080×1920` vertical YouTube Shorts or `?aspect=16:9` for landscape films, drive visuals deterministically via `st.start(t => ...)`, and mux `espeak-ng` narration + procedural SFX from `eratrace/audio.py` + burned-in safe-zone captions.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine upstream --style ev:3d-globe-network --duration 20 --out ev_globe.mp4
  python3 -m eratrace studio --list-upstream --pure-code-only
  ```

## 2. `stickman-video-director` (`doorlessai/stickman-video-director`, MIT)
- **Path:** `engines_upstream/stickman-video-director/`
- **CLI engine:** `--engine stickman_native`
- **Runtime dep:** `@napi-rs/canvas` (for `b10-window/stage.cjs`) + Playwright/FFmpeg
- **Verified status:** `showcase_40s` combines `b10-window` (20s) + `b5-causal-interruption` (10s) + `b5-mei-event-relay` (10s) with zero errors.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine stickman_native --style showcase_40s --width 960 --height 540 --fps 8 --out stickman_40s.mp4
  ```

## 3. `claude-animation-skills` (`artemnovitckii/claude-animation-skills`, MIT)
- **Path:** `engines_upstream/claude-animation-skills/`
- **CLI engine:** `--engine claude_anim`
- **Runtime deps:** `gsap` (runtime-only, **never** redistributed in git) + `three@0.170.0`
- **Verified status:** **12 / 13** template styles verified as standalone MP4s: `kurzgesagt`, `anthropic`, `dan-koe`, `graph`, `minimalistic-graphics`, `ps2`, `map-route`, `low-poly`, `minecraft`, `breakdown`, `roblox`, `sims`. (`vox` fires an asset-load Event offline.)
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine claude_anim --style ps2 --duration 4 --width 540 --height 960 --fps 8 --out cas_ps2.mp4
  python3 -m eratrace studio --engine claude_anim --style showcase_40s --width 540 --height 960 --fps 8 --out cas_40s.mp4
  ```

## 4. `lemo-opuscar` (`lemomo-ai/lemo-opuscar`, MIT code only)
- **Path:** `engines_upstream/lemo-opuscar/`
- **CLI engine:** `--engine upstream --style lo:<slug>`
- **Runtime dep:** `three@0.170.0` (Playwright Chromium + FFmpeg)
- **Verified status:** **87 / 98** pure-code (`41` live-captured); `8` need local image assets, `2` need Polyhaven HDRs (`data-physical`, `teardown`), `1` has no HTML (`oscilloscope-math`). `CC-BY-NC-4.0` upstream docs and the trademarked `living-screencast`/Clawd demo are **excluded** for license safety.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine upstream --style lo:bauhaus-shapes --duration 40 --out lo_bauhaus.mp4
  ```

## 5. `code-cartoon-skill` (`krisuuu2/code-cartoon-skill`, MIT)
- **Path:** `engines_upstream/code-cartoon-skill/`
- **CLI engine:** `--engine code_cartoon`
- **Runtime dep:** `three@0.159.0` (installed under `engines_upstream/_runtime/three159/`)
- **Verified status:** Continuous multi-style `balloon.html` engine — **8 / 16** scenes verified fast on CPU (`comic`, `pixel`, `bauhaus`, `flow`, `ascii`, `lowpoly`, `drawing`, `end`); heavy raymarch/wobble scenes (`book`, `chrome`) require a hardware GPU.
- **Example CLI:**
  ```bash
  python3 -m eratrace studio --engine code_cartoon --style comic --duration 12 --width 540 --height 960 --fps 6 --out cc_comic.mp4
  ```

## Cross-Workspace Install & Path Resolution

`installers/install.py` makes all 5 engines work from **any** workspace:
- Default install (`python3 installers/install.py --agent claude --target /path`) writes `.eratrace_repo.json` pointing to this clone's `engines_upstream/`.
- Self-contained install (`--with-upstream`) copies all 5 core MIT repos (~63 MB, excluding `_runtime/`, preserving every `LICENSE`).
- Full install (`--with-all-upstream`) also copies `claude-animated-shorts`, `pixelfx`, and `earshot`.
- Runtime setup (`--setup-runtime`) installs the optional runtime-only npm deps into `<upstream_dir>/_runtime/`.
- Override anytime via `ERATRACE_UPSTREAM_DIR=/path/to/engines_upstream`.
