# Long-Form Production Pipeline & Crash Recovery

EraTrace handles **Shorts (15–60 s)**, **Standard videos (5–10 min)**, **Documentaries (10–30 min)**, and **Long-Form Features (30–120+ min)** without exhausting RAM or losing progress on interruption.

## Three Explicit Production Modes

1. **`PLAN_ONLY`** — strictly zero image/video rendering and zero FFmpeg encoding. Writes plan, budget estimate, script, storyboard, and exact runnable commands.
2. **`PREVIEW`** — renders fast low-resolution draft chunks (e.g., 480p or 540×960 at 12–15 fps), builds a real multi-frame contact sheet (`*.qa.jpg`), and runs automated QA checks for creator approval.
3. **`FULL_RENDER`** — renders full target resolution and FPS (e.g., 1080×1920 or 1920×1080 at 24–30 fps), mixes audio/SFX, burns optional overlay captions, assembles via FFmpeg concat demuxer, and runs complete QA verification.

## Honest Duration & Resource Validation

Before rendering, `eratrace` calculates frame count, estimated peak disk usage, and rough **unbenchmarked heuristic budget** based on detected CPU cores and RAM (clearly labeled as an estimate until locally timed on the host). Duration support is **never** assumed:
- Check free disk space against required temp chunk + final export size (with safety multiplier).
- Validate resolution, FPS, and total duration bounds before starting.
- Warn clearly on CPU-only machines when attempting 30m+ or 4K exports and recommend chapter-by-chapter rendering.

## Chunking, Caching, Checkpoints & Retries

1. **Scene-wise Chunking:** Every scene renders independently into `cache/scenes/<scene_id>_<sha256>.mp4` so peak RAM stays flat regardless of total film length.
2. **Content-Addressed Caching:** Each chunk hash includes scene spec, preset parameters, cast definitions, resolution, FPS, and audio slice hash. Editing Scene 7 only re-renders Scene 7.
3. **Atomic Checkpointing:** `project_state.json` is updated via temp-file + atomic `os.replace()` after every completed chunk.
4. **Bounded Retries:** Failed scene encodes retry up to `--retries N` (default `2`, range `0–3`), stepping down encoder thread count/preset safely on retry.
5. **Crash Recovery (`--resume`):** Re-running with `--resume` validates existing chunk files via `ffprobe`, skips intact chunks, cleans corrupt partials, and picks up exactly where the run stopped.
6. **Stream-Copy Concat Assembly:** Intact scene chunks sharing codec/FPS/resolution are concatenated with `ffmpeg -f concat -safe 0 -c copy` for fast, lossless final assembly, then muxed with the final audio mix.
