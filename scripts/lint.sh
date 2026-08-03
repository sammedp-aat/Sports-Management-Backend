#!/usr/bin/env bash
# ============================================================
#  lint.sh — run static analysis (Ruff)
#
#  Placeholder. Assumes a virtual environment is active.
# ============================================================

set -euo pipefail

echo "==> Ruff: linting"
ruff check config apps tests

echo "==> Ruff: import sorting check"
ruff check --select I config apps tests

echo "==> Black: formatting check"
black --check --line-length 120 config apps tests

echo "==> Lint clean."
