# Compliance, Licensing & Release Hygiene

## Strict Free Engine Policy

- No paid image/video/audio generation APIs.
- No mandatory API keys, subscriptions, or cloud logins.
- No automatic fallback to paid services.
- No hidden telemetry, analytics beacons, or remote uploads of user audio/scripts.
- All visuals render deterministically through local executable code.

## Intellectual Property & Attribution Rules

- Keep EraTrace public branding owned by **EraTrace / Flixora**.
- Never redistribute third-party paid packs, copyrighted music, proprietary character rigs, or scraped footage.
- Never remove or strip legally required dependency notices (`LICENSE`, `THIRD_PARTY_NOTICES.md`).
- When distributing binaries or Docker images that include GPL-enabled builds of FFmpeg (`libx264`) or eSpeak NG, comply with their respective GPL license terms.
- Keep private research notes outside the public Git repository.

## Platform / YouTube Disclosure Checklist

Include this reminder in every final delivery package:
- Verify factual claims and cite sources honestly (never invent statistics or historical links).
- Check YouTube's current **Altered or Synthetic Content** disclosure rules when publishing realistic or AI-assisted media.
- Confirm you hold license/rights for any user-supplied voiceover, music, fonts, or archival images.
- Avoid misleading clickbait titles or thumbnails that misrepresent the actual video content.

## Release Readiness Checklist (Honesty Gate)

Before tagging or publishing a release:
- All claimed tests were actually executed and passed (`pytest`).
- All claimed preview images/GIFs were actually rendered by this repository's code.
- Preset counts accurately separate `implemented_executable`, `render_verified`, and `roadmap_target`.
- No fake badges, fake download counts, or untested performance claims exist in `README.md`.
- Repository visibility changes and public releases require explicit creator approval.
