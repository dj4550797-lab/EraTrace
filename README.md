<p align="center">
  <img src="assets/brand/eratrace-banner.png" alt="EraTrace by Flixora — Universal Open-Source AI Video Production Skill" width="100%" />
</p>

<h1 align="center">EraTrace</h1>
<p align="center">
  <strong>Universal Open-Source AI Video Production Skill — by Flixora</strong><br/>
  One installable agent skill for channel strategy, fact-checked scripting, storyboarding, 24 cinematic camera moves, multi-view sculpted character animation, IPA phoneme lip-sync, tactile paper-cutout dioramas, stylized Three.js WebGL2 3D worlds, broadcast documentary maps, procedural foley, automated QA, and YouTube SEO — powered strictly by free local code.
</p>

<p align="center">
  <strong>License:</strong> MIT &nbsp;•&nbsp;
  <strong>Status:</strong> Pre-release (awaiting v1.0.0 approval) &nbsp;•&nbsp;
  <strong>Paid APIs:</strong> Zero &nbsp;•&nbsp;
  <strong>Telemetry:</strong> None
</p>

---

## Multi-View Studio Character Turnaround (Front / 3/4 / Side / Rear)

Original sculpted outfits (belted trench coat, satchel, scarf, cap, glasses, bob hair, articulated hands & fingers, grounded shoes, and 10-viseme phoneme mouth interiors) — rendered procedurally by [`eratrace/renderer/studio_character.py`](eratrace/renderer/studio_character.py):

![EraTrace Studio v2.2 Multi-View Character Turnaround](assets/previews/character_turnaround_v2.png)

---

## Native renderer correction — real source engines, not approximation

The original Cairo demos remain available, but they are **not substitutes for native visual styles**. The main timeline can now render original scenes directly through native upstream templates and Three.js material/studio code. Source directories are left unchanged. Four new editable examples were actually rendered with local Chromium and FFmpeg; each includes a QA sheet and timed subtitles. These visual-only demos have silent audio, not narration.

| Native production | Actual animated preview | Editable project |
| --- | --- | --- |
| Native animated solar graph | [![Graph](docs/gallery/previews/native_solar_output.gif)](docs/gallery/media/native_solar_output.mp4) | [Project](examples/native_demos/solar_output/project.json) |
| Native 3D city route | [![Route](docs/gallery/previews/native_city_route.gif)](docs/gallery/media/native_city_route.mp4) | [Project](examples/native_demos/city_route/project.json) |
| Native exploded field sensor | [![Exploded device](docs/gallery/previews/native_device_layers.gif)](docs/gallery/media/native_device_layers.mp4) | [Project](examples/native_demos/device_layers/project.json) |
| Native glass-product material and lighting | [![Glass sensor](docs/gallery/previews/native_glass_sensor.gif)](docs/gallery/media/native_glass_sensor.mp4) | [Project](examples/native_demos/glass_sensor/project.json) |

[See all playable demos and all indexed style statuses](https://dj4550797-lab.github.io/EraTrace/). Follow [native renderer setup and authoring](references/native-renderers.md) to render your own story. Do not run an upstream demo and call it an original production. A catalog entry or imported effect is not proof of an executable story adapter, and the unverified styles must still be authored, rendered, and inspected.

---

## Real Rendered Studio v2 Benchmarks (No Mockups, No Paid APIs)

All four productions below were rendered locally inside this repository using **strictly free local engines** (Cairo, NumPy, Three.js r188 WebGL2 via SwiftShader, eSpeak NG offline IPA/narration, and FFmpeg 6.1.1).

### 1. Mid-Century Cinematic 2D Story (15s @ 1920×1080, 24 fps)
Three distinct painted gouache environments (`boulevard` → `courtyard` fountain → `riverside` dusk), sunbeams, wrought-iron balconies, awnings, and multi-view articulated cast.

<table>
  <tr>
    <td align="center" width="44%"><img src="assets/previews/demo_midcentury_15s.gif" alt="15s Mid-Century 2D animated preview" width="100%" /><br/><sub>Real 15s Mid-Century 2D animation</sub></td>
    <td align="center" width="56%"><img src="assets/previews/qa_midcentury_2d_1080p.jpg" alt="1080p Mid-Century 2D QA contact sheet" width="100%" /><br/><sub>8-frame QA contact sheet (0 blank, 0.0s A/V delta)</sub></td>
  </tr>
</table>

### 2. Tactile Paper-Cutout Diorama (15s @ 1920×1080, 24 fps / 12 fps puppet cadence)
Seamless procedural cotton-fiber cardstock grain, deckle-edge ridges, multi-depth soft shadows, hanging moon & clouds on craft threads, glowing cottage windows, and brass-brad jointed puppets.

<table>
  <tr>
    <td align="center" width="44%"><img src="assets/previews/demo_papercut_15s.gif" alt="15s Paper-Cutout animated preview" width="100%" /><br/><sub>Real 15s tactile paper-cutout animation</sub></td>
    <td align="center" width="56%"><img src="assets/previews/qa_papercut_v2_1080p.jpg" alt="1080p Paper-Cutout QA contact sheet" width="100%" /><br/><sub>8-frame QA contact sheet (0 blank, 0.0s A/V delta)</sub></td>
  </tr>
</table>

### 3. Detailed Stylized 3D Animation — Three.js WebGL2 (15s @ 1920×1080, 8 fps CPU SwiftShader)
Real 3D geometry, GLSL atmospheric sky dome, flowing water ripple shader with shoreline foam, `PCFSoftShadowMap` sunlight, arched stone bridge with glowing lamps, village cottages, autumn foliage clusters, drifting 3D leaves, and articulated 3D cast.

<table>
  <tr>
    <td align="center" width="44%"><img src="assets/previews/demo_stylized_3d_15s.gif" alt="15s Three.js WebGL2 3D animated preview" width="100%" /><br/><sub>Real 15s Three.js WebGL2 3D animation</sub></td>
    <td align="center" width="56%"><img src="assets/previews/qa_stylized_3d_1080p.jpg" alt="1080p 3D QA contact sheet" width="100%" /><br/><sub>8-frame QA contact sheet (0 blank, 0.0s A/V delta)</sub></td>
  </tr>
</table>

### 4. Broadcast Documentary & Cartographic Atlas (3:00 / 180s @ 1280×720, 12 fps)
12 chaptered scenes combining theatrical serif title slates, Indian Ocean cartographic atlas with monsoon wind streamlines & trade routes, animated timelines, illustrative data charts, archival source dossiers, and host briefings with **Professor Kabira** & **Nova**.

![3-Minute Documentary QA Contact Sheet](assets/previews/qa_documentary_3min.jpg)

---

## Verified Benchmark Results (Measured on This Host)

Host: Linux x86_64, 4 vCPUs, 15.64 GB RAM, CPU-only (SwiftShader software WebGL2), FFmpeg 6.1.1, eSpeak NG 1.51.

| Production | Resolution / FPS | Duration | Frames | Render Time | Size | A/V Sync Δ | Blank Frames |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `01_midcentury_2d_1080p.mp4` | `1920×1080 @ 24 fps` | 15.0 s | 360 | 75.5 s | 3.33 MB | **0.0 s** | **0** |
| `02_papercut_v2_1080p.mp4` | `1920×1080 @ 24 fps` | 15.0 s | 360 | 87.3 s | 3.70 MB | **0.0 s** | **0** |
| `03_stylized_3d_1080p.mp4` | `1920×1080 @ 8 fps` | 15.0 s | 120 | 217.6 s | 4.76 MB | **0.0 s** | **0** |
| `04_documentary_3min.mp4` | `1280×720 @ 12 fps` | **180.0 s (3:00)** | 2,160 | 160.0 s | 16.88 MB | **0.0 s** | **0** |

> **Honest Known Polish Notes Found During Visual QA:**
> - On `02_papercut_v2_1080p.mp4` Act III (`wave` while holding a lantern), the original render overlapped Maya's raised wrist; this has been fixed in [`studio_character.py`](eratrace/renderer/studio_character.py) and re-verified via [`verify_papercut_act3.png`](assets/previews/verify_papercut_act3.png).
> - On `04_documentary_3min.mp4`, the initial `archive_dossier` render clipped the last 2 letters of *"Navigation Dossier"*; this has been fixed in [`documentary_v2.py`](eratrace/renderer/documentary_v2.py) and re-verified via [`sample_dossier_fixed.png`](assets/previews/sample_dossier_fixed.png).
> - All 4 Studio v2 benchmark films now ship compact web-streamable H.264 MP4 copies inside [`docs/gallery/media/`](docs/gallery/media/) so every gallery card plays directly in the browser on GitHub Pages.
> - Three.js 1080p renders run at ~0.55 fps on CPU-only SwiftShader; hardware GPUs run substantially faster (not benchmarked here).

---

## Batch 3 — Unified Visual Studio (8 Isolated MIT Upstream Suites + 3 Full 1080p@30fps Original Stories)

**Batch 3** shifts EraTrace into a **unified, adapter-driven studio** combining Flixora's original engines with **8 isolated, license-verified MIT upstream executable engines** under [`engines_upstream/`](engines_upstream/) (preserving every upstream `LICENSE`/`NOTICE.md` and strictly excluding non-MIT docs, `Clawd`/trademarked demos, and upstream media — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)):

- **16 new reusable, JSON-configurable Cairo engines** ([`eratrace/renderer/studio_styles.py`](eratrace/renderer/studio_styles.py)) wired directly into the main [`pipeline.py`](eratrace/renderer/pipeline.py) timeline (narration, phoneme lip-sync, subtitles, transitions, SFX, SHA-256 resume caching, and QA): `stickman_story`, `backrooms_horror`, `noir_comic_thriller`, `cel_anime_80s`, `kurzgesagt_vector`, `archive_lighttable`, `briefing_board`, `battle_map_tactics`, `assembly_line_diagram`, `circuit_board`, `aviation_blackbox_radar`, `ai_automation_pipeline`, `art_deco_cinema`, `bauhaus_shapes`, `chalkboard_lecture`, `ascii_crt`.
- **Parameterized Blender 4.0 Cycles CGI builder** ([`eratrace/engines/blender_scenes.py`](eratrace/engines/blender_scenes.py)) supporting configurable `subject`, `lighting`, and `camera_move` (`product_capsule` + `cyber_neon` + `dolly_in` rendered & inspected!).
- **3 original `1920×1080 @ 30fps` narrated & subtitled multi-scene stories** proving true reusability across stickman dialogue, horror/archive/radar switching, and science/engineering switching in one project JSON.
- **Unified Catalog & Adapter Layer:** [`eratrace/unified_catalog.py`](eratrace/unified_catalog.py) (`315` total entries, `266` PixelFX code effects) + [`eratrace/adapters_upstream.py`](eratrace/adapters_upstream.py) (strict-offline Chromium runner supporting native `window.READY`/`window.render(t)` and `?capture=1&hud=0` hooks).

![EraTrace Studio Batch 3 — Reusable Pipeline Stories & Engines](assets/previews/batch3_showcase_board.png)

> **Honest Visual QA Notes Found in Batch 3:**
> - On `story_sleep_stickman`, fixed a `ctx.line_width` typo and shifted the Act 1 study desk behind center-gap so neither stickman clips behind the desk.
> - On `blender_product_capsule`, the glowing cyan lens sphere slightly touches the middle gold ring; queued for minor radius/Z polish in the next CGI batch.
> - On the 13 YouTube reference URLs, automated browser discovery hit Google's bot-verification gate (`HTTP 429`, `/sorry/index`), so no automated bypass or scraping was attempted.

---

## Exact 5-Repo 40-Second Native-Engine Showcases (Same Skill = Same Exact Output)

Every 40.0-second video below was rendered **offline** directly by the **exact real isolated MIT upstream engine** inside [`engines_upstream/`](engines_upstream/) via EraTrace's unified CLI (`14` engines, zero Cairo downgrades, zero looping, zero paid APIs — full notices in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), kept strictly separate from Flixora's **46 original demos**):

### 1. `explainer-video` — 40.0s (`ev:3d-globe-network` 20s + `ev:battle-map-tactics` 20s)
<table>
  <tr>
    <td align="center" width="40%"><img src="docs/gallery/five_repos_40s/demo_02_explainer_video_40s.gif" alt="40s explainer-video animated preview" width="100%" /><br/><sub>Play <a href="https://dj4550797-lab.github.io/EraTrace/gallery/five_repos_40s/demo_02_explainer_video_40s.mp4">40.0s MP4</a> (3.16 MB, 0 errors)</sub></td>
    <td align="center" width="60%"><img src="docs/gallery/five_repos_40s/demo_02_explainer_video_40s_qa.jpg" alt="40s explainer-video QA contact sheet" width="100%" /><br/><sub>Earth → NY–London → fiber cable → repeater → LEO sat → Cannae double envelopment</sub></td>
  </tr>
</table>

### 2. `lemo-opuscar` (MIT code only) — 40.0s (`lo:bauhaus-shapes`, continuous from `FULL=52s`)
<table>
  <tr>
    <td align="center" width="40%"><img src="docs/gallery/five_repos_40s/demo_01_lemo_opuscar_40s.gif" alt="40s lemo-opuscar animated preview" width="100%" /><br/><sub>Play <a href="https://dj4550797-lab.github.io/EraTrace/gallery/five_repos_40s/demo_01_lemo_opuscar_40s.mp4">40.0s MP4</a> (645 KB, 61.7s, 0 errors)</sub></td>
    <td align="center" width="60%"><img src="docs/gallery/five_repos_40s/demo_01_lemo_opuscar_40s_qa.jpg" alt="40s lemo-opuscar QA contact sheet" width="100%" /><br/><sub>Continuous Bauhaus Constructivist compound-interest kinetic film</sub></td>
  </tr>
</table>

### 3. `stickman-video-director` — 40.0s (`b10-window` 20s + `b5-causal-interruption` 10s + `b5-mei-event-relay` 10s)
<table>
  <tr>
    <td align="center" width="40%"><img src="docs/gallery/five_repos_40s/demo_04_stickman_director_40s.gif" alt="40s stickman-video-director animated preview" width="100%" /><br/><sub>Play <a href="https://dj4550797-lab.github.io/EraTrace/gallery/five_repos_40s/demo_04_stickman_director_40s.mp4">40.0s MP4</a> (420 KB, 76.1s, 0 errors)</sub></td>
    <td align="center" width="60%"><img src="docs/gallery/five_repos_40s/demo_04_stickman_director_40s_qa.jpg" alt="40s stickman-video-director QA contact sheet" width="100%" /><br/><sub>Moonlit IK window walk + dog-on-lap causal interruption + coffee-spill relay</sub></td>
  </tr>
</table>

### 4. `claude-animation-skills` — 40.0s (10 × 4.0s exact native templates)
<table>
  <tr>
    <td align="center" width="32%"><img src="docs/gallery/five_repos_40s/demo_03_claude_anim_40s.gif" alt="40s claude-animation-skills animated preview" width="100%" /><br/><sub>Play <a href="https://dj4550797-lab.github.io/EraTrace/gallery/five_repos_40s/demo_03_claude_anim_40s.mp4">40.0s MP4</a> (660 KB, 0 errors)</sub></td>
    <td align="center" width="68%"><img src="docs/gallery/five_repos_40s/demo_03_claude_anim_40s_qa.jpg" alt="40s claude-animation-skills QA contact sheet" width="100%" /><br/><sub><code>kurzgesagt</code> · <code>anthropic</code> · <code>dan-koe</code> · <code>graph</code> · <code>minimalistic-graphics</code> · <code>ps2</code> · <code>map-route</code> · <code>low-poly</code> · <code>minecraft</code> · <code>breakdown</code></sub></td>
  </tr>
</table>

### 5. `code-cartoon-skill` — 40.0s (`balloon.html`: `comic` + `pixel` + `bauhaus` + `flow`)
<table>
  <tr>
    <td align="center" width="32%"><img src="docs/gallery/five_repos_40s/demo_05_code_cartoon_40s.gif" alt="40s code-cartoon-skill animated preview" width="100%" /><br/><sub>Play <a href="https://dj4550797-lab.github.io/EraTrace/gallery/five_repos_40s/demo_05_code_cartoon_40s.mp4">40.0s MP4</a> (2.24 MB, 0 errors)</sub></td>
    <td align="center" width="68%"><img src="docs/gallery/five_repos_40s/demo_05_code_cartoon_40s_qa.jpg" alt="40s code-cartoon-skill QA contact sheet" width="100%" /><br/><sub>Halftone comic panels → sunset pixel RPG → Bauhaus poster → flow-field streamlines</sub></td>
  </tr>
</table>

> **Reproduce exact same outputs from the EraTrace skill & CLI** (runtime-only deps stay gitignored under `engines_upstream/_runtime/`):
> ```bash
> npm --prefix engines_upstream/_runtime install three@0.170.0 gsap @napi-rs/canvas
> npm --prefix engines_upstream/_runtime/three159 install three@0.159.0
> python3 -m eratrace studio --engine upstream        --style ev:3d-globe-network --duration 20 --out ev_globe.mp4
> python3 -m eratrace studio --engine upstream        --style lo:bauhaus-shapes   --duration 40 --out lo_bauhaus.mp4
> python3 -m eratrace studio --engine stickman_native --style showcase_40s        --width 960 --height 540 --fps 8 --out svd_40s.mp4
> python3 -m eratrace studio --engine claude_anim     --style showcase_40s        --width 540 --height 960 --fps 8 --out cas_40s.mp4
> python3 -m eratrace studio --engine code_cartoon    --style comic --duration 12 --width 540 --height 960 --fps 6 --out cc_comic.mp4
> # Resumable 40-second batch runner for all 229 pure-code upstream jobs:
> python3 scripts/render_all_266_40s.py --dry-run
> ```
> *Honest scale note:* Rendering every single one of the **266** individual upstream styles × 40 seconds on CPU-only SwiftShader takes hundreds of CPU-hours and exceeds GitHub repo size limits; the 5 full **40.0s** exact-engine showcases above + 7 shorter audit MP4s are rendered and verified here, and [`scripts/render_all_266_40s.py`](scripts/render_all_266_40s.py) provides checkpointed resumable execution for local GPU hosts or CI runners.

---

## Live MIT Upstream Engine Audit (Why We Wire Upstream Engines Directly)

Instead of replacing mature upstream 3D/2D WebGL engines with simplified Cairo shapes, EraTrace runs the **real MIT-licensed upstream engines** inside [`engines_upstream/`](engines_upstream/) directly via `python3 -m eratrace studio --engine upstream --style <ev:slug|lo:slug>`:

![Real MIT Upstream Engine Audit — 16 Live-Captured 1080p/4K Frames](assets/previews/upstream_engines_audit_board.png)

> **Attribution & Honesty Notice:** The 16 frames above (and the recorded playable audit clips inside [`docs/gallery/upstream_demos/`](docs/gallery/upstream_demos/)) were captured **offline** from the real isolated MIT upstream suites (`lemomo-ai/lemo-opuscar` MIT code only & `doorlessai/explainer-video` MIT — full notices in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)). They are **NOT** claimed as original Flixora artwork or stories.

| Upstream Suite (Isolated MIT) | Total Audited | `pure_code_webgl_or_canvas` | `uses_three` | Non-Pure-Code / Asset Gaps (Reported Honestly) |
| --- | --- | --- | --- | --- |
| `doorlessai/explainer-video` | **132** | **127** | 118 | `5` `embedded_raster_b64` (`casually-minimal-doodle`, `finance-diorama-3d`, `lemmino-noir-dossier`, `polity-year-morph`, `wealth-compounding`) |
| `lemomo-ai/lemo-opuscar` (MIT code only) | **98** | **87** | 77 | `8` `needs_local_img_assets`, `2` `needs_polyhaven_hdr` (`data-physical`, `teardown`), `1` `no_html` (`oscilloscope-math`); plus `1` excluded trademarked demo (`living-screencast`/Clawd) |
| **Combined HTML/WebGL Audit** | **230** | **214 (93.0%)** | **195** | Full per-entry JSON at [`docs/gallery/data/upstream_230_audit.json`](docs/gallery/data/upstream_230_audit.json) |

---

## Batch 2 — 16 Upgraded & New Verified Studio Demos (Blender Cycles, Manim & 1080p/720p Styles)

**Batch 2** integrates every local renderer directly into the unified **`python3 -m eratrace studio`** CLI, executes **real headless Blender 4.0 Cycles CPU** and **Manim Community v0.22.1** renders, upgrades 4 Batch 1 styles (`arch_daylight`, `globe_satellite`, `watercolor_botanical`, `manga_action`), and adds **10 new distinct verified demos**:

![EraTrace Studio Batch 2 — 16 Upgraded & New Verified Demos](assets/previews/batch2_showcase_board.png)

> **Live Gallery (GitHub Pages):** https://dj4550797-lab.github.io/EraTrace/

---

## Batch 1 — Initial Visual Studio Expansion (13 Playable Demos)

![EraTrace Batch 1 — 13 Distinct Real Rendered Studio Styles](assets/previews/batch1_13_styles_board.png)

---

## Honest Studio Metrics & Unified Catalog

| Metric | Value | Notes |
| --- | --- | --- |
| Unified Catalog Entries | **315** | `46` verified original MP4; `260` source imported (not verified); `7` original engines awaiting demo; `1` native spec adapter awaiting demo; `1` excluded (`living-screencast`/Clawd) |
| Verified Original Flixora MP4 Demos | **46** | Playable in [gallery](docs/gallery/) — zero upstream demo videos mixed in |
| Exact 5-Repo 40s Native Showcases | **5** | Full **40.0s** each inside [`docs/gallery/five_repos_40s/`](docs/gallery/five_repos_40s/) (0 errors, 0 blank frames, MIT attributed) |
| Live MIT Upstream Audit MP4s | **7** | Recorded offline inside [`docs/gallery/upstream_demos/`](docs/gallery/upstream_demos/) for capability audit (MIT attributed — NOT claimed as original Flixora art) |
| Audited Pure-Code MIT Upstream Engines | **214 / 230** | Directly executable via `--engine upstream --style <ev:*\|lo:*>` (full audit in [`upstream_230_audit.json`](docs/gallery/data/upstream_230_audit.json)) |
| Isolated MIT Upstream Suites | **8** | `explainer-video` (`132`), `lemo-opuscar` (`98` MIT code only), `stickman-video-director` (`20` presets), `claude-animation-skills` (`15` dirs), `pixelfx` (`266` FX modules), `earshot`, `claude-animated-shorts`, `code-cartoon-skill` |
| Production CLI Engines | **14** | `web3d`, `web2d`, `batch2`, `batch3`, `midcentury`, `papercut`, `documentary`, `three3d`, `blender`, `manim`, **`upstream`**, **`code_cartoon`**, **`claude_anim`**, **`stickman_native`** |
| Production Engine Modes | **3** | `pure_code` (default free local), `ai_assisted` (opt-in external), `hybrid_code_ai` |
| Programmatic Camera Moves | **24** | [`eratrace/camera.py`](eratrace/camera.py) |
| Phoneme Lip-Sync Visemes | **10 + REST** | Local `espeak-ng` IPA + energy alignment in [`eratrace/phonemes.py`](eratrace/phonemes.py) |
| Expansion Status | **5-Repo 40s Native Parity Verified** | Resumable batch runner ready for remaining styles — **no stable `v1.0.0` release published yet**. |

---

## Additional 19-Category Core Engine Gallery

![EraTrace 19-Category Visual Engine Gallery](assets/previews/gallery_19_categories.png)

---

## Quick Start

```bash
# 1. Check host capabilities (CPU, RAM, disk, FFmpeg, Cairo, RAQM, eSpeak NG, Node/Chrome, Blender, Manim)
python3 -m eratrace doctor

# 2. (Optional) Install isolated three@0.170.0 (MIT) for lemo-opuscar/explainer-video GTAOPass support
npm --prefix engines_upstream/_runtime install three@0.170.0

# 3. List all 11 studio engines or inspect the 214 pure-code MIT upstream engines
python3 -m eratrace studio --list
python3 -m eratrace studio --list-upstream --pure-code-only

# 4. Render any audited MIT upstream engine directly offline
python3 -m eratrace studio --engine upstream --style ev:3d-globe-network --duration 5 --out out/globe.mp4

# 5. Validate a 30-minute blueprint with ZERO rendering (PLAN_ONLY)
python3 -m eratrace plan --project examples/documentary_blueprint.json --mode PLAN_ONLY

# 6. Render a fast preview + QA contact sheet + SRT/VTT/ASS
python3 -m eratrace preview --project examples/short_story.json --out out/short_preview.mp4

# 7. Run automated tests
python3 -m pytest -v
```

### Install Into Any Compatible Agent

```bash
python3 installers/install.py --agent antigravity --target /path/to/workspace
python3 installers/install.py --agent codex       --target /path/to/workspace
python3 installers/install.py --agent claude      --target /path/to/workspace
python3 installers/install.py --agent gemini      --target /path/to/workspace
python3 installers/install.py --agent cursor      --target /path/to/workspace
python3 installers/install.py --agent chatgpt     --target /path/to/output
```

---

## Documentation

- [Installation Guide](docs/INSTALL.md) · [Usage Examples](docs/USAGE.md) · [Architecture](docs/ARCHITECTURE.md)
- [Visual Catalog](docs/VISUAL_CATALOG.md) · [System Requirements](docs/SYSTEM_REQUIREMENTS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Contributing](CONTRIBUTING.md) · [Security Policy](SECURITY.md) · [Changelog](CHANGELOG.md) · [Third-Party Notices](THIRD_PARTY_NOTICES.md)

## License

EraTrace's original code, skill instructions, visual designs, character sheets, examples, and branding are created by **Flixora** under the [MIT License](LICENSE). Third-party runtime dependencies (including optional MIT-licensed **Three.js**, FFmpeg, Cairo, Pillow, NumPy, SciPy, and eSpeak NG) retain their respective licenses as documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
