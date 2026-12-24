<p align="center">
  <img src="assets/brand/eratrace-banner.png" alt="EraTrace by Flixora — Universal Open-Source AI Video Production Skill" width="100%" />
</p>

<h1 align="center">EraTrace</h1>
<p align="center">
  <strong>Universal Open-Source AI Video Production Skill — by Flixora</strong><br/>
  One installable agent skill for channel strategy, fact-checked scripting, storyboarding, 24 cinematic camera moves, 2-bone IK character animation, procedural foley, lip-sync, subtitles, chunked long-form rendering, automated QA, and YouTube SEO — powered strictly by free local code.
</p>

<p align="center">
  <strong>License:</strong> MIT &nbsp;•&nbsp;
  <strong>Engine Policy:</strong> 100% Free Local CPU &nbsp;•&nbsp;
  <strong>Paid APIs Required:</strong> Zero &nbsp;•&nbsp;
  <strong>Telemetry:</strong> None
</p>

---

## Real Rendered Visual Gallery (19 Categories)

Every frame below was rendered locally by EraTrace's own executable Python/Cairo/NumPy/3D engines inside this repository — **no AI image generators, no mockups, no fake screenshots**.

![EraTrace 19-Category Visual Engine Gallery](assets/previews/gallery_19_categories.png)

## Real Rendered Animated Short Preview & QA Sheet

Rendered directly from [`examples/short_story.json`](examples/short_story.json) (`paper_night_lantern`, `9:16`, offline `espeak-ng` draft voice + lip-sync + procedural foley + `iris` & `paper_tear` transitions):

<table>
  <tr>
    <td align="center" width="38%">
      <img src="assets/previews/short_story_demo.gif" alt="Real rendered EraTrace 9:16 animated short preview" width="240" /><br/>
      <sub>Real rendered 9:16 preview GIF (7.25s, 3 scenes)</sub>
    </td>
    <td align="center" width="62%">
      <img src="assets/previews/short_story_qa.jpg" alt="EraTrace automated 8-frame QA contact sheet" width="100%" /><br/>
      <sub>Automated 8-frame QA contact sheet (0 blank frames, 0.15s A/V sync delta, IK pass)</sub>
    </td>
  </tr>
</table>

---

## Honest Studio Metrics

| Metric | Value | Notes |
| --- | --- | --- |
| Visual Categories | **19** | All 19 categories backed by executable engines |
| Implemented Executable Presets | **57** | 3 distinct parameter presets per category |
| Render-Verified Hero Presets | **19** | Recorded in [`presets/verified_manifest.json`](presets/verified_manifest.json) |
| Long-Term Catalog Target | 500+ | Tracked honestly as roadmap (`443` remaining — not claimed as built) |
| Programmatic Camera Moves | **24** | Implemented in [`eratrace/camera.py`](eratrace/camera.py) |
| Procedural SFX / Foley Types | **9** | Pure Python/NumPy synthesis in [`eratrace/audio.py`](eratrace/audio.py) |
| Automated Pytest Suite | **26 passed** | Verified locally via `python3 -m pytest -v` |

---

## Key Capabilities

- **Universal Agent Skill Spec:** Root [`SKILL.md`](SKILL.md) + Antigravity workspace entry [`.agents/skills/eratrace/SKILL.md`](.agents/skills/eratrace/SKILL.md) + progressive-disclosure [`references/`](references/).
- **Cross-Agent Portable Installer:** Supports **Google Antigravity**, **Gemini CLI**, **OpenAI Codex**, **Claude Code**, **Cursor**, **ChatGPT** (instructions pack), and generic Agent Skills hosts.
- **Strict Free Local Engine:** Zero external image/video APIs, zero required API keys, zero automatic paid fallback, zero telemetry.
- **Capability Detection Before Production:** Probes CPU, RAM, disk, FFmpeg, Cairo, Pillow/RAQM, NumPy, SciPy, eSpeak NG, Node, Chrome, and system fonts first (`python3 -m eratrace doctor`).
- **Channel Intelligence (Zero Fabrication):** Onboarding audit, evidence-based 0–100 rubric scoring, 10 trending-slot candidates (explicitly marked for live verification when offline), 10 evergreen topics, 10 niche opportunities, and `topics.jsonl` duplicate tracking. Never invents RPM, analytics, or live trend data.
- **Full Production Director:** Research/fact-checking labels (`verified`, `disputed`, `unverified`, `fiction`), narrative blueprints for Shorts, 5–10m videos, 30m documentaries, and long-form films, plus persistent original cast (`Aarav`, `Maya`, `Professor Kabira`, `Pip`, `Nova`).
- **Real Animation Engines:**
  - **Cairo 2D** — cartoon, paper cutout, ink, archive documentary, stickman, horror, sci-viz, animated maps, motion graphics, whiteboard, stop motion (12fps stepped), environments, historical, anime-inspired, hybrid.
  - **Pixel Art** — true virtual pixel buffer with Bayer dithering and quantized IK sprites.
  - **Pure-CPU 3D / 2.5D / Isometric** — perspective & isometric projection, Lambert directional light, fog, ink outlines, and 2D articulated cast cards inside 3D worlds.
- **2-Bone Analytic IK & Lip-Sync:** Law-of-cosines IK with strict reach clamping, 13 actions, facial emotions, blinking, draped scarf physics, and speech-energy/ZCR lip-sync.
- **Three Explicit Modes:** `PLAN_ONLY` (strictly zero rendering), `PREVIEW` (fast draft + QA sheet), and `FULL_RENDER` (chunked SHA-256 cached render, atomic checkpoints, bounded retries, `--resume` crash recovery).
- **Audio & Captions:** Optional user narration, optional offline `espeak-ng` draft voice, optional licensed BGM (**off by default**), safe-margin overlay captions, and SRT/VTT/ASS export.
- **Automated QA & SEO:** FFprobe decode check, A/V sync delta, blank-frame check, IK invariants, prop continuity audit, subtitle monotonicity, 5 title options, chaptered description from real timings, tags ≤ 500 chars, thumbnail extraction, and disclosure checklist.

---

## Quick Start

```bash
# 1. Check your local environment
python3 -m eratrace doctor

# 2. Browse the honest visual catalog
python3 -m eratrace catalog --summary

# 3. Validate a 30-minute blueprint with ZERO rendering
python3 -m eratrace plan --project examples/documentary_blueprint.json --mode PLAN_ONLY

# 4. Render a real 9:16 preview + contact sheet + SRT/VTT/ASS
python3 -m eratrace preview --project examples/short_story.json --out out/short_preview.mp4

# 5. Run the automated QA test suite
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

- [Installation Guide](docs/INSTALL.md)
- [Usage Examples](docs/USAGE.md)
- [Architecture Overview](docs/ARCHITECTURE.md)
- [Visual Preset Catalog](docs/VISUAL_CATALOG.md)
- [System Requirements](docs/SYSTEM_REQUIREMENTS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Third-Party License Notices](THIRD_PARTY_NOTICES.md)

---

## License

EraTrace's original source code, skill instructions, visual presets, character designs, examples, and brand assets are created by **Flixora** and released under the [MIT License](LICENSE). Third-party runtime dependencies retain their respective licenses as documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).