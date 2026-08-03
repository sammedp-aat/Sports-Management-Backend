#!/usr/bin/env bash
# ============================================================
#  test.sh — run the test suite with coverage
#
#  Placeholder. Assumes a virtual environment is active.
# ============================================================

set -euo pipefail

echo "==> Running pytest with coverage"
pytest --cov=config --cov=apps --cov-report=term-missing

echo "==> Done."
