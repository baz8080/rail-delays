# Code style

Adds to `.house/style/`. Everything there applies.

## Shared helpers

Before writing one of these again, use the one that exists:

- `delay_cause.text.plain`, `readable` and `sentences`: a notice field as plain text, with the
  apology template and the editing marks taken out, and split into sentences. Nothing reads a
  cause from a field that has not been through `readable` (`CLAUDE.md` § Data-shape traps);
- `delay_site.model.DUBLIN`: the Europe/Dublin zone;
- `delay_site.model.months`, `by_month` and `days_in`: calendar months;
- `delay_site.render._esc`: every value interpolated into the site's HTML (`html.escape`, with
  `None` as an empty string);
- `statusui` (`when`, `stamp`, `fmt_day`, `month_label`, `assemble`, `sitemap`, `robots`): the
  page pieces the four status sites share (`CLAUDE.md` § The UI is shared).

## Comments

Beyond the list in general § Comments, a dependency nothing else records also earns a comment.
The data-shape traps in `CLAUDE.md` are what a comment worth keeping looks like here.

## CSS

The scale and colour variables are statusui's. `delay_site/site.css` defines no custom
properties of its own.

## Style check

This repo has no changed-lines style check of its own and should not grow one: the shared one
will arrive through the house sync. Until then the pages are followed by hand and `/simplify`
reads every round.

## Dashes

Owner's rule, writing § Punctuation: `scripts/no-em-dash.sh` refuses an en dash in a numeric range
too, and stays a plain byte grep. A range here is written with a hyphen (`2019-2024`). The script
reads every tracked file, so it is stricter than the page by design, the same as in lifts.

## Proving a sweep safe

The house page's "affected test suites" means the full suite with `LIFT_STATUS_DATA_DIR` set to a
`lifts-data` checkout: without it `tests/test_site_real.py` skips. A change that should not move
the site is also proved by building it before and after and comparing the two `out/site/` trees.
