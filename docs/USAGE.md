# Usage Examples

## 1. Check Host Capabilities

```bash
python3 -m eratrace doctor
```

## 2. Browse Visual Presets & Honest Counts

```bash
python3 -m eratrace catalog --summary
python3 -m eratrace catalog --category paper_cutout
python3 -m eratrace catalog --engine proj3d
```

## 3. Channel Onboarding & Topic Menu

```bash
python3 -m eratrace channel \
  --name "Curious Atlas" \
  --url "new" \
  --purpose "Visual history and science explainers" \
  --subs 0 --views 0 --uploads 0 \
  --niche "Science & History" \
  --languages "en,hi" \
  --countries "IN,US" \
  --frequency "2/week"

python3 -m eratrace topics --project my_film --niche "History & Engineering" --menu
python3 -m eratrace topics --project my_film --remember "How Ancient Builders Cooled Cities"
```

## 4. Plan Only (Strictly Zero Rendering)

```bash
python3 -m eratrace plan --project examples/documentary_blueprint.json --mode PLAN_ONLY
```

## 5. Fast Preview & QA Contact Sheet

```bash
python3 -m eratrace preview --project examples/short_story.json --out out/short_preview.mp4
```

Outputs:
- `out/short_preview.mp4`
- `out/short_preview.qa.jpg` (8-frame real contact sheet)
- `out/short_preview.srt`, `.vtt`, `.ass`
- `out/short_preview.timing.json`

## 6. Full Render With Crash Resume

```bash
python3 -m eratrace render --project my_film/project.json --mode FULL_RENDER --resume --retries 2
```

Re-running the exact same command skips intact SHA-256 cached scene chunks and resumes only missing or modified scenes.

## 7. Procedural SFX Synthesis & YouTube SEO Pack

```bash
python3 -m eratrace sfx --name paper_rustle --out out/rustle.wav --duration 0.6
python3 -m eratrace seo --project examples/short_story.json --timing out/short_preview.timing.json --video out/short_preview.mp4 --thumbnail out/thumb.png --thumb-at 3.2
```
