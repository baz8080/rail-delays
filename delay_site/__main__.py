"""`python -m delay_site --data-dir <dir>` writes out/site/."""

from __future__ import annotations

import argparse
import os
import sys
from datetime import UTC, datetime

import statusui

from . import render


def main(argv=None):
    parser = argparse.ArgumentParser(prog="delay_site")
    parser.add_argument("--data-dir", default=os.environ.get("LIFT_STATUS_DATA_DIR", "."))
    parser.add_argument("--out", default="out/site")
    parser.add_argument("--fail-over-budget", action="store_true", help="exit 1 when the first page is over the budget")
    args = parser.parse_args(argv)
    try:
        size, report = render.build(args.data_dir, args.out, datetime.now(tz=UTC))
    except ValueError as problem:
        sys.exit(str(problem))
    print(f"wrote {args.out}")
    print(report)
    return statusui.budget_exit(size, statusui.INITIAL_BUDGET, args.fail_over_budget)


if __name__ == "__main__":
    sys.exit(main())
