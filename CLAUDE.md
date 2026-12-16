# Working in this repository

<!-- house-style:begin - managed by baz8080/baz8080-house-style; change it there, not here -->
@.house/CLAUDE.md
<!-- house-style:end -->

Two things live here: `delay_cause`, which reads what an Irish Rail service
message says went wrong, and `delay_site`, a static site generator that turns
the collected notices into https://baz8080.github.io/rail-delays. **Both run on
the standard library alone** - `pyproject.toml` declares no runtime dependencies,
and the one build-time dependency is the shared `statusui` design layer in the
`site` group. Keep it that way.

**There is no collector here and there will not be.** `baz8080/lifts` polls the
feed every 30 minutes and writes it to `baz8080/lifts-data`; this repository
reads those logs. One endpoint returns the whole feed in one response, so a
second poller would double the request rate on a credentialed API for bytes that
are already on disk. `baz8080/lifts` `notes/delays-site.md` has the numbers.

```bash
uv run python -m delay_site --data-dir <dir>              # build out/site/
uv run python -m delay_cause --data-dir <dir> report      # every notice beside the cause it states
uv run python -m delay_cause --data-dir <dir> unread      # clauses no rule read, and notices stating none
uv run python -m delay_cause --data-dir <dir> golden      # regenerate tests/fixtures/delay-cause-golden.json
uv run --group dev ruff check
uv run python -m unittest discover -s tests -t .
```

Plain `python3` works for all of these too; uv only pins the interpreter, to the
3.14 in `.python-version`. `requires-python` says **3.11**, the same floor the
collector repository keeps for Raspberry Pi OS bookworm, so that code can move
between the two without a syntax surprise. CI runs the tests on both.

The data is `baz8080/lifts-data`, normally checked out at `../lifts-data`. Set
`LIFT_STATUS_DATA_DIR` to it or pass `--data-dir`. `tests/test_site_real.py`
skips without it; everything else runs on a bare clone.

## The UI is shared - change it upstream

Tokens, base CSS, the row/bar/card components and the JS helpers come from
[`../statusui`](https://github.com/baz8080/statusui), a **uv git dependency
pinned in `uv.lock`** and inlined into every page at build by
`statusui.assemble()`. Edit it there, push, then `../statusui/rollout.sh` bumps
the pin in each site. This site's own rules are `delay_site/site.css`.

This is the fourth consumer, after uisce, esb and lifts, and the last in
`rollout.sh`'s loop, which expects this checkout at `../rail-delays`.

## Data-shape traps

- **`start` is the train's scheduled departure**, not the start of the
  disruption. "The 09:50 Dublin Connolly to Belfast" carries `start`
  2026-08-28T09:50:00. On a lift notice in the sibling repository the same field
  means something else entirely.
- **`eventStops` describes what is affected right now and is not an identity.**
  It empties part-way through a notice's life on the same polls `locationCodes`
  does (186 of the 361 notices are seen both with a route and without one), and
  on a multi-leg notice it is the list of services still affected, so its first
  leg moves as they recover. A key that takes the field as it arrives gives 671
  disruptions where there are 392; `model.resolve` repairs both shapes.
- **The head carries the minutes**, so it changes at almost every poll. Nothing
  may key on it.
- **The apology sentence ends in the word "caused".** 300 of the 416 notices
  carry it and two carry a real "caused by", so `delay_cause.text` strips the
  template before anything reads a cause.
- **Four "Test HIM Alert Message" notices are in the corpus**, telling customers
  to ignore them. They are live tests on the real feed.
- **A run that failed is not a run that saw nothing.** The horizon is the newest
  successful run, and days past it are "no data", never a quiet day. A day that
  has not happened yet is neither: it is its own cell, "still to come".

## Settled - don't re-litigate without reading the note

| Decision | Where |
|---|---|
| One disruption is one event, not one notice: keyed on `start` plus the resolved `eventStops` route, because Irish Rail re-words a live notice as it develops and the collector's key fractures on the head | `notes/site.md` § One disruption is one event |
| `eventStops` empties out like `locationCodes`, and on a multi-leg notice its first leg moves as services recover, so the route is resolved from the `start` rather than taken as it arrives and a multi-service start keys on the start alone. `start` alone for everything was rejected: it would have merged 6 same-minute pairs into 3 events that never happened | `notes/site.md` § `eventStops` empties out, § A multi-leg `eventStops` |
| A day's family breakdown does not partition the day, because one disruption can name a fault and its knock-on. The row carries the total separately and nothing sums the breakdown | `notes/site.md` § The day bar |
| The subject is disruption, not the word "delay": a head filter drops "Services suspended between Newry and Portadown", the worst event on the corpus. Lift outages, test alerts and reduced-capacity notices are excluded, the last of those counted and named on the page because it is a third of the feed, and judged on every wording a disruption ever had rather than its newest | `notes/site.md` § What counts as a disruption |
| Minutes are never summed, anywhere. The naive total overstates by 1.26x and mixes one observed train with a forecast over a line. Each disruption shows the worst figure it ever claimed, prefixed "at least" because a range reads at its lower bound | `notes/site.md` § The minutes are never added up |
| No percentage and no on-time performance: there is no published roll of services that ran, so there is nothing to divide by | `notes/site.md` § No denominator |
| The day bar's bands are cut from the corpus and not from round numbers, and a real-corpus test fails when the newest month stops spreading across them | `notes/site.md` § The day bar |
| A notice's cause is read from its own clause into eleven corpus-derived categories, each with a family. A cause naming another delay is a `consequence`, never a peer of a signalling fault; "an incident on the line" is never decoded; "an operational issue" is a non-answer with its own category | `notes/cause-reading.md` |
| No routes view, no feeds, no CSV, no shards, and nothing about when a disruption ended. Each one is a decision with a reason | `notes/site.md` § What the page does not have yet |
| A delays site is a repository of its own reading `lifts-data`, not a second collector and not a poll target | `baz8080/lifts` `notes/delays-site.md` |
| Nothing dispatches this site's build. `lifts-data` asks for the lift site's and only that one, so the two late crons are the whole cadence here until a second step there names this workflow and `SITE_BUILD_TOKEN` is widened to this repository. Both are owner actions in another repository | `notes/site.md` § How this gets published |
| The page's words were read back against uisce, esb and lifts: one name per thing, the day caption merged the two ways it said "no cause", a day still to come is its own cell and not "no data", the row's bare timestamp moved inside the phrase it measures, the stale box became the reddened stamp the sibling static pages use, and the footer took esb's disclosure shape. Nothing it counts moved | `notes/site.md` § The content pass |
| Both of Irish Rail's fields stay on a row, its headline and its body. Showing the body alone was rejected: 232 of 262 heads are not verbatim inside their body, and the head is where a platform, a held train or a bus transfer is named | `notes/site.md` § The content pass, Rejected |
| The day bar drops `--fair`: at 22px it read as the same colour as `--good`, the way esb's own day cells found. Three bands past zero (1-3, 4-9, 10 or more) replace four, cut where 41 days of corpus splits evenly; the top band stays open-ended because nothing has reached 30. The no-data caption names the collector instead of repeating "data" next to "nothing listed" | `notes/site.md` § The day bar's colours and words, reviewed |
| "Cell" never reaches a reader on any of the four sites; this page's one visible use became "box". The header's sub line stopped repeating the row cards, the "notice going up" disclosure took lifts' pairing but not its claim that a disruption "ends" (this site tracks no end), and "Collected data" / "Lift outages" left the footer | `notes/site.md` § More words read back, from a live review |
| Hovering a day box did nothing on every build this site ever shipped: `bindDayCaption()` was inlined but never called, and the bar had no `.row`/`.card` ancestor for its handler to find the day's `.daycap` in. Both fixed; `TheHoverCaptionActuallyFires` pins the call and the markup so it cannot regress silently | `notes/site.md` § Hovering did nothing |
| The day caption dropped its family breakdown for a plain count: it read as a sentence competing with the row below it, and could sum to more than the total by design (a fault and its own knock-on both count), which reads as a mistake rather than the documented behaviour it is. `FAMILY_LABEL` left `render.py` with it | `notes/site.md` § The day caption stopped naming families |
| The disruption list pages client-side past `PAGE_SIZE` (10) rather than gaining a server-side page or a count floor: every row still ships in the month's own budget, `pageDelays()` only changes what is on screen. Not corpus-derived, a plain readability choice. Later pages are `hidden="until-found"`, so find-in-page and links reach them and `beforematch` moves the pager | `notes/site.md` § The disruption list paged client-side; § Find-in-page reaches the hidden pages (2026-10-02) |
| Three chips shortened - "Knock-on delay", "Passenger issue", "Incident on the line" - each because the dropped words repeated something already sitting next to the chip in the row or added nothing the 41 `incident` causes ever actually state | `notes/site.md` § Two chips got shorter |
| The footer's four disclosures are one: "How to read a disruption" plus the source-code line. "How a cause is read", "What this measures", "What this cannot tell you" and the "notice going up" paragraph all restated ground `notes/site.md` already covers in more depth, and left with them: the page's last link to `baz8080/lifts`, and `render.py`'s now-unread `START` marker | `notes/site.md` § The footer lost the rest of its disclosures |
| "A report of a vulnerable person near/on the line" (15 clauses, found 2026-09-17) is read as `INCIDENT`, the same refusal-to-decode as "a tragic incident ... emergency services". "A points issue" (2 clauses) was left unread: real and specific, but two clauses is thinner evidence than any category here was built on | `notes/cause-reading.md` § A euphemism found after the count above was taken |
| The banner prints `Updated 44 minutes ago` rather than `Data to <stamp>`, from statusui's `freshness()`. The old rejection was wrong that a static page can only print a build-time age; the 15 KB it would have cost was real, and was fixed by splitting `freshness.js` out upstream behind `<!--UI-JS-FRESH-->`. The stamp stays in the HTML for a reader with no JS, the stale sentence is the shared one, and the browser gets `STALE_TO_READER` (24h) rather than `STALE_AFTER` (10h) because nothing dispatches this build | `notes/site.md` § The banner prints an age |
| "Newest first, by when Irish Rail first listed the notice" is "Newest first" - every row underneath already carries the date. The capacity count went from twenty-six words to six: "142 trains had reduced capacity, but they are not counted as a disruption" (fixed from an initial "delay" - the one word this page's whole subject avoids) | `notes/site.md` § "Newest first" and the capacity count shortened |
| The origins panel's intro, the tiles' labels and the legend all shortened on the same pass: "named something that went wrong" to "named a cause", "named no cause at all" to "named no cause", every band in the legend lost "listed" ("nothing", "1 to 3", "4 to 9", "10 or more") - the hover caption's own "nothing listed" is untouched | `notes/site.md` § Four more trims, and one word fixed |
| The `.when` minutes badge folded into the row's `.sum` sentence. esb pulled the same span for the same reason and lifts' one is a derived figure its notices never state, so the sibling precedent the question was raised on points the other way. The figure itself stays: on 20 of 346 disruptions the quoted wording eased or dropped it, and that is the only place worst-rather-than-newest is visible | `notes/site.md` § The minutes badge folded into the row's sentence |
| `showAge()` and its `<!--UI-JS-FRESH-->` sit in an inline script directly after the banner, not at the end of the body, so a stale sentence that wraps is in place before first paint. No `data-wait` gate: nothing else on this page changes after it | `notes/site.md` § The age is swapped in under the banner (2026-10-02) |

Decisions go in `notes/`, dated, with the rejected alternatives and their
numbers. Add a row here when one closes something off - this file carries
pointers only, never the rationale, or it becomes the thing it exists to fix.

## Comments

**Comment sparingly.** Say **why**, not what - never a paraphrase of the line
below, a heading for an obviously-named block, or an explanation of a standard
flag. Do not restate a settled decision at each site that follows it: state it
once, in `notes/` or the PR, and let the code stand.

A comment earns its place only when it records something the reader cannot see:
an external system's behaviour, a measurement, a dependency nothing else
records, a reason the obvious approach was rejected, or a trap that would
otherwise be refactored away. The data-shape traps above are what that looks
like in code.

One line where one will do. If the reasoning needs a paragraph it belongs in the
commit message, the PR, or `notes/`, not above the line. No docstring on a test
whose name already says what it asserts, and none on a function whose name and
signature already say it.

## Punctuation

**No em dashes.** Not in the site's prose, the code comments, `notes/`, commit
messages, PR bodies, issue bodies or the replies in a session. The house dash is
a spaced hyphen - like this one. `scripts/no-em-dash.sh` checks the tracked
files; the prose outside the repository is on whoever is writing it.

## Before changing anything the site publishes

`tests/test_site_real.py` runs the pipeline against the real corpus: every
disruption lands in exactly one month, no lift or escalator notice leaks in,
folding never loses a sighting, two disruptions never share a key, no page
states a percentage, and the newest month is inside the budget. If it fails,
something moved in the model or in the feed - find out which before adjusting
the model to make it pass.

`tests/fixtures/delay-cause-golden.json` is every cause `delay_cause` reads,
beside the head and body it read it from, for all 416 notices on the corpus -
the ones it finds nothing in included, because a pattern that starts finding a
cause where there is none is the failure those pin against. It replays pinned
inputs, so it needs no data checkout. Corpus growth passes; a withdrawn wording
stays as a test vector. Regenerate with `golden`, read the diff, commit it with
the change.

The 500 KB initial-load budget is printed by every build and asserted by the
render tests. It holds because a reader arriving cold gets one month and never
the archive; keep it that way.

## Looking at the built site

```bash
python3 -m delay_site --data-dir ../lifts-data                   # writes out/site/
/opt/pw-browsers/chromium-1194/chrome-linux/chrome --headless --no-sandbox \
  --disable-gpu --hide-scrollbars --window-size=980,1500 --virtual-time-budget=3000 \
  --screenshot=/tmp/site.png file://$PWD/out/site/index.html
```

**Its layout viewport never goes below 500px**, whatever `--window-size` says, so
a rule under a narrower breakpoint can only be seen by raising it in a copy of
the built page, and an element hanging off the right edge of the PNG is not
proof of overflow - compare `scrollWidth` with `clientWidth` instead.
