#!/usr/bin/env bash
# Tests the site and builds it on current data.
# usage: uv run scripts/check-site.sh [delay_site arguments]
# The Build site workflow runs this before taking a new statusui. statusui's CI runs it too,
# with its own copy of statusui, so don't put `uv run` in front of the commands here.
set -euo pipefail

if [ -z "${LIFT_STATUS_DATA_DIR:-}" ]; then
  LIFT_STATUS_DATA_DIR="$(mktemp -d)"
  export LIFT_STATUS_DATA_DIR
  trap 'rm -rf "$LIFT_STATUS_DATA_DIR"' EXIT
  git clone -q --depth 1 https://github.com/baz8080/lifts-data "$LIFT_STATUS_DATA_DIR"
fi

python -m unittest discover -s tests -t .
python -m delay_site "$@"
