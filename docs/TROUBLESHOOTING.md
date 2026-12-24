# Troubleshooting

## `PLAN_ONLY` runs when I asked for a video
- Check `python3 -m eratrace doctor`. If `ffmpeg`, `ffprobe`, `Pillow`, or `numpy` is listed under `missing_for_render`, install it and re-run.
- Confirm your `project.json` or CLI `--mode` flag is set to `PREVIEW` or `FULL_RENDER`.

## `pycairo` fails to install
- Install system headers first:
  - Ubuntu/Debian: `sudo apt-get install -y libcairo2-dev pkg-config`
  - macOS: `brew install cairo pkg-config`

## Hindi / Devanagari captions appear broken or unjoined
- Run `python3 -m eratrace doctor` and confirm `Pillow / RAQM : OK / OK`.
- Install `libraqm` and an open Devanagari font (e.g., `fonts-noto-core` on Ubuntu/Debian).

## Render interrupted mid-way on a long video
- Re-run with `--resume`. EraTrace checks each chunk in `.eratrace_cache/scenes/` with `ffprobe`, skips intact chunks, and only re-renders missing or damaged scenes.
- To force a clean rebuild, pass `--no-resume`.

## Offline `espeak-ng` sounds robotic
- `espeak-ng` is strictly a free **draft timing voice**. For publishing, record your own narration or supply an authorized audio file via `audio.voice_path` in `project.json`.
