#!/bin/bash
# Axis Engineering Skill Installer
# Usage: curl -sL https://raw.githubusercontent.com/lotusboy/axis-engineering/main/install-skill.sh | bash
# Usage (Claude Code): curl -sL .../install-skill.sh | bash -s -- --claude

set -e

# Overridable for testing against a local checkout instead of the published branch
REPO_URL="${REPO_URL:-https://raw.githubusercontent.com/lotusboy/axis-engineering/main/.agents/skills/axis-engineering}"

# Detect Claude Code: --claude flag, or the CLAUDECODE env var it actually sets
# (CLAUDE_CODE_VERSION was never a real Claude Code env var - auto-detect was dead code)
INSTALL_FOR_CLAUDE=false
if [ "$1" = "--claude" ] || [ -n "$CLAUDECODE" ] || [ -n "$CLAUDE_CODE_VERSION" ]; then
  INSTALL_FOR_CLAUDE=true
fi

if [ "$INSTALL_FOR_CLAUDE" = true ]; then
  TARGET_DIR=".claude/skills/axis-engineering"
  echo "Installing Axis Engineering Agent Skill for Claude Code..."
else
  TARGET_DIR=".agents/skills/axis-engineering"
  echo "Installing Axis Engineering Agent Skill..."
fi

# Files to install, relative to the skill folder
FILES="
SKILL.md
LICENSE
references/vocabulary.md
references/recipes.md
references/anti-patterns.md
assets/contract-template.md
assets/review-schema.json
assets/review-example.json
assets/fixtures/login.ts
scripts/axis-validate.py
scripts/test_axis_validate.py
scripts/requirements.txt
"

# Download every file to a temporary folder first.
# Nothing in $TARGET_DIR changes until every download has succeeded,
# so a failed re-install leaves the existing skill intact.
STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT

for f in $FILES; do
  echo "Downloading $f..."
  mkdir -p "$STAGE_DIR/$(dirname "$f")"
  if ! curl -fsSL "$REPO_URL/$f" -o "$STAGE_DIR/$f" || [ ! -s "$STAGE_DIR/$f" ]; then
    echo "" >&2
    echo "Download failed: $REPO_URL/$f" >&2
    echo "Nothing was changed in $TARGET_DIR/." >&2
    exit 1
  fi
done

# All downloads succeeded - move the files into place
for f in $FILES; do
  mkdir -p "$TARGET_DIR/$(dirname "$f")"
  mv -f "$STAGE_DIR/$f" "$TARGET_DIR/$f"
done

echo ""
echo "✅ Axis Engineering skill installed to $TARGET_DIR/"
echo ""

if [ "$INSTALL_FOR_CLAUDE" = true ]; then
  echo "Detected by: Claude Code"
else
  echo "Detected by: Cursor, Devin Desktop (formerly Windsurf/Cascade), OpenAI Codex, GitHub Copilot"
  echo ""
  echo "⚠️  Claude Code users: run with --claude flag to install to .claude/skills/"
  echo "   curl -sL .../install-skill.sh | bash -s -- --claude"
fi

echo ""
echo "Visit https://agentskills.io for more information on how agents use skills."
