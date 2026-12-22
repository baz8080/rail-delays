#!/usr/bin/env bash
# Tests the site and builds it on current data. Run by this repo's Build site workflow before
# it takes a new statusui, and by statusui's CI: uv run scripts/check-site.sh
# The commands are bare so that statusui's CI can run them with its own copy of statusui.
set -euo pipefail

if [ -z "${LIFT_STATUS_DATA_DIR:-}" ]; then
  LIFT_STATUS_DATA_DIR="$(mktemp -d)"
  export LIFT_STATUS_DATA_DIR
  git clone -q --depth 1 https://github.com/baz8080/lifts-data "$LIFT_STATUS_DATA_DIR"
fi

python -m unittest discover -s tests -t .
python -m delay_site
