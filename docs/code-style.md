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
- `statusui` (`when`, `stamp`, `fmt_day`, `month_label`, `assemble`, `sitemap`, `robots`,
  `size_report`, `budget_exit`): the page pieces and build checks the four status sites share
  (`CLAUDE.md` § The UI is shared).

## Comments

Beyond the list in general § Comments, a dependency nothing else records also earns a comment.
The data-shape traps in `CLAUDE.md` are what a comment worth keeping looks like here.

## Code copied between repos

Some files here are close copies of files in another repo. If you fix a bug in one, check the other.

- `scripts/check-site.sh`: in lifts and esb
- `tests/test_site_cli.py`: in lifts

## The statusui pin

- **Owner's rule, pull-requests "Branch, draft, ready" 1:** the Build site workflow commits a new
  statusui pin to `main` without a PR, after this site's tests and build pass. The change was
  looked at in statusui's own PR. Nothing else in `uv.lock` moves this way.

## CSS

The scale and colour variables are statusui's. `delay_site/site.css` defines no custom
properties of its own.

## Style check

No changed-lines check of its own: the shared one comes through the house sync.

## Dashes

Owner's rule, writing § Punctuation: no en dash either, not even in a numeric range. Barry writes
a plain hyphen wherever a dash is needed, so a range here is `2019-2024`. The shared style check
refuses both dashes on every changed line of every text file.

## Proving a sweep safe

The house page's "affected test suites" means the full suite with `LIFT_STATUS_DATA_DIR` set to a
`lifts-data` checkout: without it `tests/test_site_real.py` skips. A change that should not move
the site is also proved by building it before and after and comparing the two `out/site/` trees.
