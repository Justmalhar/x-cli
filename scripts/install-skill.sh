#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORKSPACE_SKILLS_DIR="${1:-$HOME/.openclaw/workspace/skills}"

mkdir -p "$WORKSPACE_SKILLS_DIR"
rm -rf "$WORKSPACE_SKILLS_DIR/x-cli"
cp -R "$REPO_ROOT/skills/x-cli" "$WORKSPACE_SKILLS_DIR/x-cli"

echo "Installed x-cli skill into: $WORKSPACE_SKILLS_DIR/x-cli"
