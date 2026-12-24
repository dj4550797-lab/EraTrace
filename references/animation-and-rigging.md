# Animation, Rigging, IK & Physics

Static Ken Burns panning over a flat image is **not** character animation. EraTrace drives real articulated characters and procedural secondary motion through `eratrace/rig.py`.

## Hierarchical 2D Skeleton & 2-Bone Analytic IK

- **Joint tree:** `root → pelvis → spine → chest → neck → head`, plus `shoulder → elbow → wrist` (L/R) and `hip → knee → ankle` (L/R).
- **2-Bone Analytic Inverse Kinematics:** Uses the law of cosines with strict reach clamping (`min_reach` to `max_reach`) so limbs **never** snap to `NaN`, invert wildly, or stretch beyond bone lengths.
- **Limb Length Invariant:** Upper and lower bone lengths are preserved within `< 0.5%` tolerance across every frame—verified automatically by `tests/test_rig_and_ik.py` and `eratrace/qa.py`.

## Core Locomotion & Action Library

- `idle` — subtle breathing chest rise, weight shift, micro head bob, natural blinking
- `walk` — contact / down / passing / up gait phases, counter-rotating arms, vertical pelvis bob
- `run` — forward torso lean, aerial flight phase, bent pumping arms, sharper footstrike impulse
- `wave` — raised arm IK arc with wrist oscillation
- `point` — directional shoulder/elbow extension with head gaze alignment
- `talk` — conversational hand beats synced to speech energy
- `hold` / `give` / `take` — explicit prop hand-off curves keeping prop attached to the owning wrist
- `jump` — anticipation crouch → launch stretch → apex tuck → landing squash → recover
- `react` — startled recoil with raised brows and shoulder lift
- `sit` / `kneel` — grounded contact targets matching surface Y coordinate

## Principles of Life

- **Squash & Stretch** — volume-preserving vertical/horizontal deformation on impacts and jumps.
- **Anticipation & Follow-Through** — wind-up before fast action; hit-stop freeze frames on sharp impacts; damped spring physics for scarves, capes, hair tips, and coat tails.
- **Facial Emotion Rig** — `neutral`, `happy`, `curious`, `sad`, `surprised`, `angry`, `scared`, `determined` (driving brow tilt/height, eyelid aperture, pupil offset, and mouth baseline).
- **Lip-Sync** — drives viseme openness & width (`closed`, `narrow`, `mid`, `open`, `wide`) from real audio amplitude envelope + spectral brightness (zero cloud APIs required).
- **Environmental Physics** — wind sway on foliage/grass, rain streaks & ground ripples, drifting dust/snow/sparks, water waves, orbiting bodies, flickering horror lamps.
