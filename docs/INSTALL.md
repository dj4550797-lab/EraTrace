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

### Optional: Isolated `three@0.170.0` Runtime (for `--engine upstream` WebGL2 Suites)
Fresh clones omit `engines_upstream/_runtime/` (gitignored). To run all 214 audited pure-code MIT upstream HTML/Canvas/WebGL engines offline with `GTAOPass.js` support:
```bash
npm --prefix engines_upstream/_runtime install three@0.170.0
python3 -m eratrace studio --list-upstream --pure-code-only
```

## 2. Portable Agent Installation

Use the bundled cross-agent installer from the repository root:

```bash
# Google Antigravity / OpenAI Codex (.agents/skills/eratrace/)
python3 installers/install.py --agent antigravity --target /path/to/your/workspace
python3 installers/install.py --agent codex --target /path/to/your/workspace

# Claude Code (.claude/skills/eratrace/)
python3 installers/install.py --agent claude --target /path/to/your/workspace

# Gemini CLI (.gemini/skills/eratrace/)
python3 installers/install.py --agent gemini --target /path/to/your/workspace

# Cursor (.cursor/rules/eratrace.mdc + .agents/skills/eratrace/)
python3 installers/install.py --agent cursor --target /path/to/your/workspace

# ChatGPT / Non-Execution Hosts (generates portable instruction pack)
python3 installers/install.py --agent chatgpt --target /path/to/output

# Generic Agent Skills Host
python3 installers/install.py --agent generic --target /path/to/skills
```

## 3. Workspace Discovery in This Repository

When opening this repository directly in **Google Antigravity**, EraTrace is already registered at:

```text
.agents/skills/eratrace/SKILL.md
```

No extra configuration or API keys are required.
