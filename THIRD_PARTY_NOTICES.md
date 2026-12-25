# Third-Party Notices

EraTrace (created by Flixora) distributes its own original code, skill instructions, visual presets, character designs, and documentation under the **MIT License** (see `LICENSE`).

EraTrace does **not** bundle proprietary assets, paid templates, or third-party AI media APIs. When run locally, EraTrace may invoke or depend on the following optional or required free/open-source software packages installed by the user. All rights and license obligations for those dependencies remain with their respective copyright holders.

## Python Dependencies

| Package | License | Role | Notes |
| --- | --- | --- | --- |
| `Pillow` | HPND (MIT-style permissive) | Raster compositing, typography, contact sheets | Required. Complex script shaping (e.g., Devanagari) uses optional `libraqm` / HarfBuzz / FriBidi system libraries when installed. |
| `numpy` | BSD-3-Clause | Procedural pixels, 3D math, audio synthesis | Required for pixel/3D/audio engines. |
| `scipy` | BSD-3-Clause | Audio filtering, resampling, envelope analysis | Optional (graceful pure-NumPy fallback for core SFX). |
| `pycairo` | LGPL-2.1-only OR MPL-1.1 | High-craft 2D vector, cartoon, paper, map, and motion graphics rendering | Dynamically linked against system `libcairo2`; not vendored inside EraTrace. |
| `PyYAML` | MIT | Optional YAML manifest/frontmatter parsing | Optional (built-in minimal parser available). |
| `jsonschema` | MIT | Schema validation for projects and presets | Optional (used in QA/CI validation). |
| `pytest` | MIT | Automated test suite | Development/QA only. |

## System / External CLI Dependencies (Installed by User, Not Bundled)

| Tool | License | Role | Notes |
| --- | --- | --- | --- |
| **FFmpeg** (`ffmpeg`, `ffprobe`) | LGPL-2.1+ (or GPL-2.0+ if built with `--enable-gpl` / `libx264`) | Video/audio encoding, concat assembly, decode verification | Invoked strictly as an external subprocess. Users redistributing binaries containing GPL-enabled FFmpeg builds must comply with FFmpeg's GPL terms. |
| **eSpeak NG** (`espeak-ng`) | GPL-3.0+ | Optional offline draft text-to-speech | Invoked strictly as an external subprocess only when the user requests offline draft TTS. |
| **Cairo** (`libcairo2`) | LGPL-2.1-only OR MPL-1.1 | Vector graphics library used by `pycairo` | Dynamically linked system library. |
| **Chromium / Playwright** | BSD-3-Clause / Apache-2.0 | Optional headless WebGL2 / HTML5 stage rendering | Not required for core CPU 2D pipeline; enables high-detail 3D rendering when present. |
| **Three.js** (`three`) | MIT | Optional procedural WebGL2 3D rendering library | Installed locally under `eratrace/web/` for stylized 3D environments; pure-CPU fallback remains available. |
| **Blender** (`blender`) | GPL-2.0+ | Optional headless Cycles/Eevee physically-based 3D renderer | Invoked strictly as an external subprocess (`shell=False`) via `eratrace/engines/adapters.py`. Not bundled with EraTrace. |
| **Manim Community** (`manim`) | MIT | Optional programmatic mathematical animation engine | Invoked strictly as an external subprocess (`shell=False`) via `eratrace/engines/adapters.py`. Not bundled with EraTrace. |

## System Fonts (Used Locally, Not Bundled)

When rendering text and captions, EraTrace resolves open-licensed fonts already installed on the host system (such as **Noto Sans**, **DejaVu Sans**, **Liberation Sans**, or **FreeSans**). Noto fonts are licensed under the SIL Open Font License 1.1; DejaVu fonts are under the Bitstream Vera / DejaVu license. Users who supply custom fonts are responsible for ensuring they hold the rights to use and redistribute them.

## Isolated Permissive Upstream Engines (`engines_upstream/`)

To preserve high visual fidelity and avoid downgrading mature open-source renderers, EraTrace isolates permissive third-party executable code inside `engines_upstream/` (separate from Flixora's original `eratrace/` code), accessed via EraTrace's adapter layer (`eratrace/adapters_upstream.py` and `eratrace/unified_catalog.py`). Each subdirectory retains its original upstream `LICENSE` (and `NOTICE.md` where present). Upstream demo videos, posters, stills, and voice tracks are **not** redistributed.

| Subdirectory | Upstream Source | License | Included Scope & Exclusions |
| --- | --- | --- | --- |
| `engines_upstream/explainer-video/` | `doorlessai/explainer-video` | **MIT** | `core/`, `styles/` (132 executable styles), `package.json`, `LICENSE`. Demo media and duplicated `docs/` excluded. |
| `engines_upstream/stickman-video-director/` | `doorlessai/stickman-video-director` | **MIT** | `skills/directing-stickman-videos/` scripts & assets (20 style presets), `LICENSE`. Demo media & `.md` docs excluded. |
| `engines_upstream/claude-animation-skills/` | `artemnovitckii/claude-animation-skills` | **MIT** | `kit/`, `skills/` (15 style dirs), `LICENSE`. Demo media & `.md` docs excluded. |
| `engines_upstream/lemo-opuscar/` | `lemomo-ai/lemo-opuscar` (`Copyright (c) 2026 SecondFirst Pty Ltd, trading as LemoLab`) | **MIT (code only)** | `core/`, `tools/`, `styles/*/demo/` (98 code-only styles), `LICENSE`, `LICENSES/MIT.txt`. Strictly **excluded** per `REUSE.toml`: all `*.md` docs (`CC-BY-NC-4.0`), `prompts/`, `style_suffix.txt`, `sheets.json`, `styles/living-screencast/` (Anthropic `Clawd` + third-party trademarks), upstream demo films/stills/posters/subtitles, voice tracks, and large `CC-BY-4.0`/`CC0` asset packs. |
| `engines_upstream/pixelfx/` | `patch-gg/pixelfx` | **MIT** | `src/` (244+ pixel-art code effects), `package.json`, `LICENSE`, `NOTICE.md`. |
| `engines_upstream/earshot/` | `Leonxlnx/earshot` | **MIT** | `earshot/` procedural SFX synthesis code & data, `pyproject.toml`, `LICENSE`. |
| `engines_upstream/claude-animated-shorts/` | `mromidev/claude-animated-shorts` | **MIT** | `templates/`, `LICENSE`. Demo media & `.md` docs excluded. |
| `engines_upstream/code-cartoon-skill/` | `krisuuu2/code-cartoon-skill` | **MIT** | `example/`, `LICENSE`. Demo media & `.md` docs excluded. |

## Zero Paid APIs / Zero Telemetry

EraTrace makes no network requests during production rendering, sends no telemetry, requires no API keys, and contains no automatic fallback to paid image, video, or audio generation services. Any optional external AI-assisted scripts present in upstream folders are disabled in strict-free mode (`pure_code`).


### Optional local native scene dependencies

The native template runtime resolves pinned npm dependencies from `eratrace/web/native-deps/package-lock.json`. Three.js is MIT; Fontsource Inter, Inter Tight, Poppins and JetBrains Mono font files use their respective SIL Open Font License 1.1 notices; GSAP is installed separately under the license shipped with its npm package (not relicensed as MIT by EraTrace). These optional packages are not vendored by this update. Installation requires registry access, but capture is local and offline. Preserve the installed package licenses; review their terms before redistribution.
