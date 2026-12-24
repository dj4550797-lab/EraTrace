# Cinematography, Camera Grammar & Continuity

Never prompt vaguely for "cinematic." Specify **where the camera starts, how it moves, where it stops, its framing, its lens feel, and what must remain constant.**

## The 24 EraTrace Camera Moves

Implemented programmatically in `eratrace/camera.py`:

| Move ID | Motion Character | Best Story Moment |
| --- | --- | --- |
| `SnapZoom` | Fast eased punch-in with micro-settle | Shock reveal, comedic beat, punchline |
| `OverheadDive` | High top-down descent toward subject | Establishing geography, sudden danger |
| `Follow` | Smooth trailing track matched to velocity | Walking, journey, pursuit |
| `DollyOut` | Steady pullback expanding environment | Isolation, aftermath, bigger picture |
| `CloseUp` | Tight face/prop framing, subtle drift | Emotion pivot, lip-sync dialogue, clue |
| `DollyIn` | Deliberate slow approach | Rising suspense, realization |
| `RisingSpiral` | Ascending helical reveal | Monumental scale, victory, mystery |
| `GroundSkim` | Low floor-level sweeping glide | Tension, footprints, approaching feet |
| `CounterMotion` | Camera glides opposite subject motion | Dynamic parallax energy, drama |
| `FPV` | Forward-leaning banking glide | Chase, flight, exploration |
| `PendulumSwing` | Gentle arc sway around pivot | Dread, contemplation, dreamlike beat |
| `Crane` | Vertical boom lift/lower with tilt | Entering or exiting a scene grandly |
| `Pan` | Horizontal rotation across vista | Connecting two subjects or locations |
| `PushIn` | Subtle focal zoom toward eye line | Intimate emphasis, key fact |
| `OTS` | Over-the-shoulder dialogue framing | Two-character tension or conversation |
| `WhipPan` | Ultra-fast lateral blur transition | Energetic cut, reaction joke, time jump |
| `SideTracking` | Lateral profile follow | Side-scrolling walk/run, street action |
| `SCurveTracking` | Graceful bezier S-path glide | Touring winding alleys, timelines, maps |
| `LowAngle` | Looking upward, heroic/imposing scale | Authority, towering threat, triumph |
| `POV` | First-person subjective eye height | Immersion, discovery, horror reveal |
| `PushOut` | Subtle retreat releasing tension | Chapter close, calm breath |
| `ReverseTracking` | Moving backward ahead of advancing subject | Expressive walking-and-talking lead |
| `TwoShot` | Balanced frame holding two characters | Relationship, negotiation, hand-off |
| `CraneOut` | Sweeping high-back pullback | Finale, legacy shot, closing reflection |

## Continuity Invariants Checklist

Every scene contract must preserve:
1. **Character Identity** — fixed palette, silhouette, outfit, height ratio, hair/accessory shapes across all shots.
2. **Prop Ownership** — track which character holds each prop (`prop_owner`) across cuts; show explicit `give`/`take` actions in wide/two-shot framing.
3. **180° Axis & Screen Direction** — maintain consistent left-to-right movement direction across consecutive cuts unless an intentional neutral/establishing shot resets the axis.
4. **Safe Margins** — keep faces and key props inside the inner 80% safe zone (leaving top/bottom clearance for mobile UI and overlay captions).
5. **Time & Location Cards** — insert crisp minimal date/place cards when jumping epochs or geographies.
