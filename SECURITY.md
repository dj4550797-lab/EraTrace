# Security Policy

EraTrace is designed as a **strictly offline-capable, zero-telemetry, zero-API-key** open-source studio skill.

## Security Principles

1. **No Required Secrets or Paid APIs:** EraTrace never requires API keys, cloud credentials, or external image/video generation endpoints.
2. **No Telemetry:** EraTrace sends no analytics, crash reports, usage pings, or audio/video uploads.
3. **Subprocess Safety:** External commands (`ffmpeg`, `ffprobe`, `espeak-ng`) are always invoked using explicit argument lists (`shell=False`) — never shell string interpolation.
4. **Input Validation:** Project JSON files, preset specs, and aspect/duration parameters are validated before rendering. Unsafe output paths or invalid frame/duration budgets are rejected early.
5. **User Audio Privacy:** User-supplied voice recordings and licensed background music stay strictly local and are never transmitted to third parties.

## Supported Versions

| Version | Supported |
| --- | --- |
| `1.0.x` | Yes |

## Reporting a Vulnerability

If you discover a security issue (such as command injection, unsafe path traversal, or unintended network access), please open a private security advisory on the repository rather than posting an exploit publicly. Include:

- Affected version and operating system
- Minimal reproduction steps
- Expected vs. actual behavior

We aim to acknowledge reports promptly and release verified fixes with regression tests.
