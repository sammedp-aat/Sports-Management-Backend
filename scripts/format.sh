#!/usr/bin/env bash
# ============================================================
#  format.sh — auto-format code (Ruff + Black)
#
#  Placeholder. Assumes a virtual environment is active.
# ============================================================

set -euo pipefail

echo "==> Ruff: formatting"
ruff format config apps tests

echo "==> Ruff: auto-fixing lint issues"
ruff check --fix config apps tests

echo "==> Black: formatting"
black --line-length 120 config apps tests

echo "==> Formatting complete."
