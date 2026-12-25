# Installing EraTrace Across Compatible Agents

EraTrace follows the **Agent Skills** open specification (`SKILL.md` + `references/` + executable package). One repository installs cleanly across every supported agent.

## 1. Install Local Python & System Prerequisites (Optional — Required for Rendering)

EraTrace runs in **`PLAN_ONLY`** mode everywhere, even without rendering tools. To enable **`PREVIEW`** and **`FULL_RENDER`**, install:

### Ubuntu / Debian
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg espeak-ng libcairo2-dev pkg-config
python3 -m pip install -r requirements.txt
python3 -m eratrace doctor
```

### macOS (Homebrew)
```bash
brew install python ffmpeg cairo pkg-config espeak-ng
python3 -m pip install -r requirements.txt
python3 -m eratrace doctor
```

### Windows (WSL2 Recommended)
Use WSL2 Ubuntu with the Linux commands above.

### Optional: Isolated 5-Repo JS Runtime (All 5 Core MIT Upstream Engines)
Fresh clones omit `engines_upstream/_runtime/` (gitignored for license hygiene). To run all 5 isolated MIT upstream engines (`explainer-video`, `stickman-video-director`, `claude-animation-skills`, `lemo-opuscar`, `code-cartoon-skill`) identically offline:
```bash
bash scripts/setup_runtime.sh
# Or manually:
npm --prefix engines_upstream/_runtime install three@0.170.0 gsap @napi-rs/canvas
npm --prefix engines_upstream/_runtime/three159 install three@0.159.0
python3 -m eratrace studio --check
```

## 2. Portable Agent Installation

Use the bundled cross-agent installer from the repository root. By default, it writes `.eratrace_repo.json` pointing to this clone's `engines_upstream/` so installed agents in other workspaces find all 5 upstream engines automatically. Add **`--with-upstream`** (~63 MB, excludes `_runtime/`) for a self-contained copy, and **`--setup-runtime`** to install the optional JS runtime deps in one step:

```bash
# Google Antigravity / OpenAI Codex (.agents/skills/eratrace/)
python3 installers/install.py --agent antigravity --target /path/to/your/workspace --with-upstream --setup-runtime
python3 installers/install.py --agent codex       --target /path/to/your/workspace --with-upstream

# Claude Code (.claude/skills/eratrace/)
python3 installers/install.py --agent claude      --target /path/to/your/workspace --with-upstream

# Gemini CLI (.gemini/skills/eratrace/)
python3 installers/install.py --agent gemini      --target /path/to/your/workspace --with-upstream

# Cursor (.cursor/rules/eratrace.mdc + .agents/skills/eratrace/)
python3 installers/install.py --agent cursor      --target /path/to/your/workspace --with-upstream

# Verify readiness anytime from any directory
python3 installers/install.py --check

# ChatGPT / Non-Execution Hosts (generates portable instruction pack — PLAN_ONLY mode)
python3 installers/install.py --agent chatgpt     --target /path/to/output

# Generic Agent Skills Host
python3 installers/install.py --agent generic     --target /path/to/skills --with-upstream
```

> Override the upstream engine location anytime with `ERATRACE_UPSTREAM_DIR=/path/to/engines_upstream`.

## 3. Workspace Discovery in This Repository

When opening this repository directly in **Google Antigravity**, EraTrace is already registered at:

```text
.agents/skills/eratrace/SKILL.md
```

No extra configuration or API keys are required.
