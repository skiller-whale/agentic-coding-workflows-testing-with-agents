#!/usr/bin/env bash
# Hosted environment setup. Runs on every boot, after ai/hle_claude_setup.yaml.
set -euo pipefail

REPO_DIR="$HOME/$DEFAULT_FOLDER"

if ! python3 -c "import pytest, hypothesis, mutmut" >/dev/null 2>&1; then
  python3 -m pip install --user -r "$REPO_DIR/requirements.txt"
fi

if ! grep -q '# testing module extras' "$HOME/.zshrc" 2>/dev/null; then
  cat << 'EOF' >> "$HOME/.zshrc"

# testing module extras
export LANG=C.UTF-8
export LC_ALL=C.UTF-8
alias python='python3'
EOF
fi

git config --global user.name >/dev/null 2>&1 || git config --global user.name "Learner"
git config --global user.email >/dev/null 2>&1 || git config --global user.email "learner@example.com"

# Skip Claude Code's first-run screens and trust the repo.
REPO_DIR="$REPO_DIR" python3 - << 'PYEOF'
import json, os

path = os.path.expanduser("~/.claude.json")
try:
    with open(path) as f:
        data = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    data = {}
data["hasCompletedOnboarding"] = True
data["hasSeenAutoDefaultNotice"] = True
data.setdefault("shiftEnterKeyBindingInstalled", True)
project = data.setdefault("projects", {}).setdefault(os.environ["REPO_DIR"], {})
project["hasTrustDialogAccepted"] = True
with open(path, "w") as f:
    json.dump(data, f, indent=4)
PYEOF

# Hide the plumbing from the file explorer. The shared setup's settings.json
# has a trailing comma, which json.load rejects.
REPO_DIR="$REPO_DIR" python3 - << 'PYEOF'
import json, os, re

path = os.path.join(os.environ["REPO_DIR"], ".vscode", "settings.json")
try:
    with open(path) as f:
        data = json.loads(re.sub(r",\s*([\]}])", r"\1", f.read()))
except (FileNotFoundError, json.JSONDecodeError):
    data = {}
data.setdefault("files.exclude", {}).update({
    "setup.sh": True,
    "requirements.txt": True,
    ".vscode": True,
    ".curriculumconfig": True,
    "docker-compose.yml": True,
    "docker-compose.override.yml": True,
    "attendance_id": True,
    "**/__pycache__": True,
    "**/.pytest_cache": True,
    "**/.hypothesis": True,
    ".exercises": True,
})
data["extensions.ignoreRecommendations"] = True
data["terminal.integrated.tabs.hideCondition"] = "singleGroup"
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w") as f:
    json.dump(data, f, indent=4)
PYEOF
