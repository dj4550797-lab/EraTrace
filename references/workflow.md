# Conversation Workflow & State Persistence

EraTrace uses a clean, 11-stage production flow designed for both desktop and mobile remote-agent conversations.

## Stages

1. **Channel Onboarding** — Collect only missing fields (link/name, purpose, subs/views/uploads, audience/niche, languages/countries, frequency).
2. **Channel Research** — Audit provided data honestly, note competitor framing, and propose topic pools (10 trending-slot candidates marked for live verification when offline, 10 evergreen, 10 niche opportunities).
3. **Topic Selection** — User picks a topic or provides a custom one. Deduplicate against `topics.jsonl`.
4. **Production Settings** — Aspect (`9:16`, `16:9`, `1:1`), duration tier (`short`, `standard`, `documentary`, `feature`), language, audio source, optional licensed BGM (default: off), and **explicit mode** (`PLAN_ONLY`, `PREVIEW`, or `FULL_RENDER`).
5. **Visual Selection or Original Theme** — Pick a verified preset from `presets/catalog.json` or author an original custom theme. Confirm the persistent cast & character sheets.
6. **Research & Script** — Fact-check claims, write clean spoken narration/dialogue separate from camera/stage metadata.
7. **Storyboard & Shot Planning** — Explicit camera move, framing, pose, emotion, prop state, transition, and continuity invariants per shot.
8. **Preview Approval** — Stop here if `PLAN_ONLY`. Otherwise render `PREVIEW` and present the contact sheet and automated checks for sign-off.
9. **Render** — Execute chunked, cached, checkpointed rendering with bounded retries and `--resume` crash recovery.
10. **Quality Inspection** — Verify decode, sync, blank/freeze frames, IK invariants, clipping, text overflow, and subtitle timing.
11. **Final Delivery & SEO Package** — Deliver MP4, SRT/VTT/ASS, timing JSON, QA contact sheet, thumbnail PNG, and optional YouTube SEO pack.

## Conversation Hygiene Rules

- Ask **only** unanswered questions—never repeat information the user already gave.
- Group tiny related confirmations concisely; offer numbered choices when mobile-friendly.
- Never dump verbose FFmpeg banners or raw Python tracebacks unless the user asks for debugging details.
- Always summarize what is saved in `<project>/project_state.json` at stage transitions so a new conversation or different agent can resume immediately.

## Cross-Conversation Resumption

Every project directory stores:
- `project.json` — editable storyboard, cast, audio paths, preset ID, production mode
- `project_state.json` — current stage, channel profile, completed scene hashes, artifact paths, QA status
- `topics.jsonl` — append-only topic memory preventing accidental repeats
- `cache/scenes/` — SHA-256 content-addressed rendered scene chunks

When resuming, read `project_state.json` first and report the exact completed stage before continuing.
