#!/usr/bin/env bash
set -euo pipefail

# EraTrace — One-Time Optional Local Runtime Bootstrap (Strict Free, No API Keys)
# Installs runtime-only JS packages into gitignored engines_upstream/_runtime/
# so all 5 isolated MIT upstream engines render identically offline.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UP="${ERATRACE_UPSTREAM_DIR:-$ROOT/engines_upstream}"

echo "[EraTrace] Installing runtime-only JS deps under: $UP/_runtime"
mkdir -p "$UP/_runtime" "$UP/_runtime/three159"

npm --prefix "$UP/_runtime" install --no-audit --no-fund three@0.170.0 gsap @napi-rs/canvas
npm --prefix "$UP/_runtime/three159" install --no-audit --no-fund three@0.159.0

echo "[EraTrace] Checking Playwright Chromium..."
python3 -c "import playwright" 2>/dev/null || echo "  TIP: pip install playwright && python3 -m playwright install chromium"

echo "[EraTrace] Running 5-repo readiness check:"
python3 -m eratrace studio --check
