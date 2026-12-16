# Code style

Adds to `.house/style/`. Everything there applies.

## Shared helpers

Before writing one of these again, use the one that exists:

- `delay_cause.read`: every cause a notice's head and body state;
- `delay_cause.text.readable` and `sentences`: a notice field as plain text with the apology
  template and the editing marks taken out, and split into sentences. `plain` only strips tags and
  entities, so the apology's "caused" is still in it (`CLAUDE.md` § Data-shape traps);
- `delay_site.model.DUBLIN`: the Europe/Dublin zone;
- `delay_site.model.months`, `by_month` and `days_in`: `YYYY-MM` month keys (`months` runs from
  the start of collection to the horizon);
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

No changed-lines check of its own: the shared one comes through the house sync.

## Dashes

Owner's rule, writing § Punctuation: `scripts/no-em-dash.sh` refuses an en dash in a numeric range
too, and stays a plain byte grep. A range here is written with a hyphen (`2019-2024`). The script
reads every tracked file, so it is stricter than the page by design.

## Proving a sweep safe

The house page's "affected test suites" means the full suite with `LIFT_STATUS_DATA_DIR` set to a
`lifts-data` checkout: without it `tests/test_site_real.py` skips. A change that should not move
the site is also proved by building it before and after and comparing the two `out/site/` trees.
