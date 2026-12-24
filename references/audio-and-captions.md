# Audio, Procedural Foley & Overlay Captions

## Audio Input Hierarchy (Strict Free Policy)

1. **User-supplied licensed narration** (`.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`) — preferred for natural human performance. Stays strictly local.
2. **Approved offline TTS (`espeak-ng`)** — draft/timing voice only when explicitly requested by the creator. Always label synthetic drafts honestly.
3. **Silent narration track with timed captions** — supported cleanly when no voice is supplied.
4. **Background music (optional, OFF by default)** — never required. When supplied by the user (must be licensed/authorized), mixes gently underneath narration (default `-18 dB` / ~12–16% amplitude).

## Procedural SFX & Foley Synthesizer (`eratrace/audio.py`)

Generated purely in Python/NumPy (optional SciPy filtering) — zero copyrighted samples:
- `whoosh` — filtered noise sweep for whip pans & transitions
- `paper_rustle` — crisp high-band bursts for paper cutout & page turns
- `footstep` — low thump + surface grit noise (wood / stone / gravel)
- `rain_ambience` — continuous pink-filtered bed + sparse droplet ticks
- `wind_ambience` — slowly modulated bandpass breeze
- `impact` — pitch-dropped sine punch + short noise transient
- `chime` — harmonic bell envelope for reveals, title cards, UI confirmations
- `riser` — ascending filtered sweep for suspense & chapter transitions
- `heartbeat` — subtle dual-pulse low thump for horror/thriller scenes

## Lip-Sync Analysis

When narration audio is present:
- Compute per-frame RMS energy envelope (aligned to project FPS, e.g., 24 or 30 fps).
- Estimate spectral centroid/zero-crossing ratio to distinguish narrow/fricative consonants from open vowels.
- Map to discrete smooth visemes (`closed`, `narrow`, `mid`, `open`, `wide`) with attack/release smoothing so mouths move naturally rather than jittering.

## Overlay Caption Doctrine

- Captions are **composited as an overlay layer** inside safe margins (~72–82% down the frame in `9:16` Shorts, lower third in `16:9` landscape), never awkwardly squashing the scene artwork upward.
- Wrap cleanly at word boundaries; flag unbreakable overflow errors before rendering.
- High-contrast readable typography (outline/shadow or soft pill backdrop) resolved from open-licensed system fonts (`Noto Sans`, `DejaVu Sans`, `Liberation Sans`).
- Complex scripts (e.g., Devanagari/Hindi) use Pillow + `libraqm` shaping when available; report plainly if `libraqm` is missing.
- Always export sidecar `SRT`, `VTT`, and `ASS` files with strictly monotonic non-overlapping timestamps.
