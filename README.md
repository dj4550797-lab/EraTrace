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
> - On `02_papercut_v2_1080p.mp4` Act III (`wave` while holding a lantern), Maya's raised wrist overlaps eyebrow height slightly.
> - On `04_documentary_3min.mp4`, the initial `archive_dossier` render clipped the last 2 letters of *"Navigation Dossier"*; this has been fixed in [`documentary_v2.py`](eratrace/renderer/documentary_v2.py) and re-verified via [`sample_dossier_fixed.png`](assets/previews/sample_dossier_fixed.png).
> - Three.js 1080p renders run at ~0.55 fps on CPU-only SwiftShader; hardware GPUs run substantially faster (not benchmarked here).

---

## Batch 1 — Complete Visual Studio Expansion (13 New Playable Demos)

In addition to the 4 Studio v2 benchmark films above, **Batch 1** adds **13 genuinely distinct rendering styles** across **Three.js WebGL2 3D**, **HTML5 Canvas 2D shaders**, and **FFmpeg analog post-FX** — every single panel below has a **real 10-second playable MP4 demo, animated GIF, thumbnail, 8-frame QA contact sheet, editable source, and measured metrics** in the searchable mobile-friendly gallery ([`docs/index.html`](docs/index.html)):

![EraTrace Batch 1 — 13 Distinct Real Rendered Studio Styles](assets/previews/batch1_13_styles_board.png)

> **Visual QA Loop Verified:** Inspection caught and fixed 3 defects before publishing Batch 1: clipped `newsroom_broadcast` scrolling ticker behind the `BRIEFING` badge, shifted `vhs_archive` `PLAY ▶` OSD below the top pill, and softened the `globe_satellite` Fresnel atmosphere halo.

---

## Honest Studio Metrics & Coverage Matrix

| Metric | Value | Notes |
| --- | --- | --- |
| Inventoried Reference Capabilities | **267** | Mapped privately at capability level in [`presets/coverage_matrix.json`](presets/coverage_matrix.json) (zero competitor links in public gallery) |
| Verified Playable Video Demos | **17** | 4 Studio v2 films (1080p 2D, 1080p Paper-Cutout, 1080p 3D, 3:00 Doc) + 13 Batch 1 MP4 demos in [`docs/gallery/`](docs/gallery/) |
| Production Engine Modes | **3** | `pure_code` (default free local), `ai_assisted` (opt-in external), `hybrid_code_ai` |
| Hardware Profiles | **3** | `cpu`, `gpu`, `lightweight` + Blender & Manim script adapters |
| Core Executable Preset Library | **57** | 19 categories, 19 hero frames render-verified in [`presets/verified_manifest.json`](presets/verified_manifest.json) |
| Programmatic Camera Moves | **24** | [`eratrace/camera.py`](eratrace/camera.py) |
| Phoneme Lip-Sync Visemes | **10 + REST** | Local `espeak-ng` IPA + energy alignment in [`eratrace/phonemes.py`](eratrace/phonemes.py) |
| Procedural SFX / Foley Types | **9** | Pure Python/NumPy in [`eratrace/audio.py`](eratrace/audio.py) |
| Automated Pytest Suite | **33 passed** | Verified locally via `python3 -m pytest -v` |
| Expansion Status | **Batch 1 Complete** | Additional style families (stickman 10–30s films, horror film, ink/woodcut/risograph, pixel RPG film, Manim & Blender executions) queued for resumable next batches — **no stable `v1.0.0` release published yet**. |

---

## Additional 19-Category Core Engine Gallery

![EraTrace 19-Category Visual Engine Gallery](assets/previews/gallery_19_categories.png)

---

## Quick Start

```bash
# 1. Check host capabilities (CPU, RAM, disk, FFmpeg, Cairo, RAQM, eSpeak NG, Node/Chrome)
python3 -m eratrace doctor

# 2. Validate a 30-minute blueprint with ZERO rendering (PLAN_ONLY)
python3 -m eratrace plan --project examples/documentary_blueprint.json --mode PLAN_ONLY

# 3. Render a fast preview + QA contact sheet + SRT/VTT/ASS
python3 -m eratrace preview --project examples/short_story.json --out out/short_preview.mp4

# 4. Run the Studio v2 benchmark suite (2D 1080p, Paper-Cutout 1080p, 3D WebGL2 1080p, 3-min Doc)
python3 scripts/render_benchmarks.py --only all

# 5. Run automated tests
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