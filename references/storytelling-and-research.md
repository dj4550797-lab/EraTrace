# Storytelling, Fact-Checking & Duration Scaling

## Fact-Checking Discipline

For documentary, historical, science, news, or geography videos:
1. Classify every key factual claim as:
   - `verified` — supported by reliable primary/scholarly sources
   - `disputed` — credible competing interpretations exist (present both neutrally)
   - `unverified` — do not assert as fact; omit or clearly label as folklore/hypothesis
   - `fiction` — explicitly label original dramatic/imaginary backstories as fiction
2. Never present legend, internet rumor, or unverified archaeological linkage as established history.
3. Log claim sources in `project.json` under `facts` so reviewers can verify every statement before publishing.

## Duration-Scaled Narrative Structures

Never stretch a thin script with repetitive filler to hit a target runtime. Scale story density to match the chosen duration:

| Tier | Aspect Default | Target Runtime | Typical Spoken Words (135–155 wpm) | Structural Blueprint |
| --- | --- | --- | --- | --- |
| `short` | `9:16` | 15–60 s | 40–150 words | Hook (0–3s) → Tension/Moment → Pivot Close-up → Payoff → Loop bridge to frame 1 |
| `standard` | `16:9` | 5–10 min | 700–1,500 words | Cold open → Context → 2–3 escalating chapters/incidents → Turning point → Resolution & takeaway |
| `documentary` | `16:9` | 10–30 min | 1,500–4,500 words | Prologue hook → 5–7 named chapters with date/location cards, evidence reveals, maps/diagrams, counter-arguments, synthesis |
| `feature` | `16:9` | 30–120+ min | 4,500–18,000+ words | 3-act feature architecture: Act I setup, Act II escalating subplots & midpoint reversal, Act III climax & epilogue; render strictly by chapter |

## Separation of Narration & Stage Direction

- Keep spoken narration and direct character dialogue in clean, copyable text without brackets, SFX tags, emojis, or camera notes.
- Store camera moves, moods, poses, props, lighting, and timing metadata separately inside `project.json` scene objects.
- Estimate runtime using actual speech pace (or actual supplied recording duration — **audio always sets true runtime**).
