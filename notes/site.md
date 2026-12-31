# What the site publishes - 2026-09-11

The first version. It reads `lifts-data/raw/messages-*.jsonl`, folds the notices
into disruptions, reads a cause out of each one and writes a page per month.
There is no collector here and there will not be: the sibling repository
`baz8080/lifts` polls the feed and its `notes/delays-site.md` records why a
second one would be waste.

Corpus throughout: the raw logs between the first poll on 2026-08-08 21:30:55Z
and 2026-09-11, 1620 successful runs.

## One disruption is one event, not one notice

Irish Rail re-words a live notice as things develop. The closure between Thurles
and Limerick Junction on 17 August is nine wordings over eight hours; the
Westport train on 4 September is sixteen. Counting notices counts the author's
keystrokes.

The collector's identity key cannot be reused. It is `head` + sorted
`locationCodes` + `start`, and on a delay notice the head carries the minutes:
"+15mins delayed" becomes "+21mins delayed" at the next poll, so the key
fractures on the field that changes most. 48 of the 322 identity groups on the
corpus already carry more than one head. That key is right for the lift site,
where a head is a fixed sentence, and it is not portable here.

**The key is `start` plus the `eventStops` origin and destination.** `start` on a
delay notice is the train's scheduled departure, not the start of the
disruption, and that is what makes it work: it identifies a train on a day.
362 of the 370 starts on the corpus carry exactly one route; of the 8 that carry
two, 6 are two real services leaving at the same minute and stay apart, and the
other 2 are the case below.

### `eventStops` empties out, exactly as `locationCodes` does

This is the trap, and it is the same one twice. `baz8080/lifts` found that
`locationCodes` goes empty part-way through a notice's life: 288 of the 497
non-lift notices lose it before they leave the feed and 21 never carry it, while
no lift or escalator notice has ever done it once.

`eventStops` goes with it, on the same polls. **186 of the 361 notices here are
seen both with a route and without one**, and in every one of those the `start`
holds still while the stops go. A key that takes the field as it arrives splits
one event into two, which is the bug this whole module exists to avoid: it gave
671 disruptions on a corpus that has 392.

So `resolve` fills the route back in. A sighting that lost its stops takes the
route its `start` carries, which is unambiguous for 362 of 370 starts; under a
start that carries two, it is matched on its wording instead. A wording alone is
never enough and is only ever consulted inside a single start: "Customer Notice:
This train has reduced capacity" is boilerplate on 36 different routes.

Rejected: **`start` alone as the key.** It merges only 12 more notices on this
corpus and it would have merged the 6 same-minute pairs into 3 events that never
happened. The route is cheap to resolve and the merge is not reversible.

### A multi-leg `eventStops` is not a journey, and its first leg moves

Found in review, after the above had already shipped. 324 of the sightings carry
one leg, and for those `eventStops[0]` is the service the notice is about. **The
rest carry up to ten, and there the list is the services still affected** - it
grows as an incident spreads and shrinks as they recover.

The Connolly signalling failure of 2026-08-20 is the worked example. One notice,
one `start`, and its leg list ran 1, then 4, then 10, then 7, with the first leg
changing from Donabate to Lansdowne Road into Maynooth to Dublin Connolly on the
way. Keyed on the first leg that is four disruptions, none of which happened.
The Westport disruption of 2026-09-03 does the same.

So a `start` whose notice ever named more than one service keys on the `start`
alone, and its route reads "Several services". 8 of the 370 starts are of that
shape. Decided per start and not per sighting, because the same notice is
single-leg at one poll and multi-leg at the next - that is precisely how the
Connolly one split.

The two repairs are the same fact twice: **the feed's location fields describe
what is affected right now, and are not an identity.** `locationCodes` empties,
`eventStops` empties and also re-orders. Anything keyed on either has to be
resolved from something that holds still, and `start` is the only field that
does.

## What counts as a disruption

Everything the feed carries except three things, and the exclusions are the
decision worth recording.

**Lift and escalator outages** go to the sibling site. A notice appearing on
both would be one outage counted twice across two sites, and a real-corpus test
fails if one leaks in.

**The four "Test HIM Alert Message" notices** are live tests published to the
real feed, telling customers to ignore them. Dropped by name, because their name
is the only thing that distinguishes them.

**Trains listed as having reduced capacity.** This one is large enough to argue
about: "Customer Notice: This train has reduced capacity" is **130 of the 392
disruptions, a third of the corpus, from two distinct headlines**, and almost all
of them give "operational reasons" as the cause. It is a template about the
seating and the catering, not about a train running late, and with it in the page
was mostly a list of identical entries saying nothing. It is counted separately
and the count is printed above each month's list: a third of the subject going
missing without a number beside it is the kind of thing this family does not do.

*Every* wording, not the newest one. A train can carry a capacity banner and a
delay banner at the same `start`, and reading only the latest filed three real
disruptions as seating notices - two technical faults and a bus transfer - which
took them off the site entirely. Found in review.

Rejected: **"every notice whose head says delay".** The prototype's filter, and
it drops exactly the events that matter most. "Services suspended between Newry
and Portadown", the worst disruption on the corpus, never uses the word; nor
does "All services cancelled following a vehicle collision at Ballyhaunis". The
subject is disruption, and the feed's own vocabulary for it is not one word.

## The minutes are never added up

176 of the 365 notices carry a minute figure. The prototype summed them into a
headline: "1,476 minutes of claimed delay" for August.

That figure is not defensible, for two separate reasons.

**It counts one event several times.** The figure is re-stated every time the
notice is re-worded. Reduced to one figure per disruption the corpus total falls
from 4584 to 3625, so the naive sum **overstates by 1.26x** - and that is with
the generous reduction, taking the worst figure each disruption ever claimed.

**The figures are not the same kind of number.** "This service departed +25
minutes behind schedule" is one train, observed. "+90 minute delays can be
expected" is a forecast over every train on a line. Donabate to Lansdowne Road
reads 25, then 60, then 80, then 90 as one signalling failure grows; Thurles to
Limerick Junction reads 60, then 34, then 30 as one closure eases. Adding those
together produces a number that is about nothing.

**Settled: no total anywhere, ever.** Each disruption shows the worst figure its
notice ever claimed, and the page says "at least", because a range like
"+15/20 minutes" is read at its lower bound. `tests/test_site_render.py` fails
if a total in minutes appears above the footer.

Worst rather than newest, because a disruption that eased from +60 to +30 was
still a +60 disruption, and one that grew from +25 to +90 was never a +25 one.

## No denominator, in this subject too

The lift site cannot say what share of lifts were working, because the feed
names a station only when something is wrong with it. The same hole is here and
it is wider: there is no published roll of the services that ran, so this site
can say how many disruptions were listed and can never say what share of trains
were late. "On-time performance" is not derivable from this feed at any effort.

The footer says so in the page's own words, and a real-corpus test asserts that
no month page states a percentage above the footer.

## The day bar

One cell per day, banded by how many disruptions were first listed that day,
with the family breakdown in the caption. The same component, and the same
caption listener, as the three sibling sites.

**The breakdown does not partition the day.** A disruption naming a signalling
fault and the knock-on it caused counts in two families, so the families add to
more than the total, and the row carries both rather than letting anything sum
the breakdown. Summing it overstated seven days in September 2026 and painted
one of them a band too dark. The caption says "16 listed, naming ..." for that
reason.

**The cuts come from the corpus, not from round numbers.** Over the 31 days to
11 September the daily count runs 1 to 24 with a median of 6. The first version
banded at 1-2, 3-5, 6-9 and 10+, and almost every day came out in the top band:
the bar was one colour and said nothing. The bands are 1-3, 4-8, 9-16 and 17+,
which split those 31 days roughly evenly.

That is a judgement about one month of data and it will want re-reading.
`tests/test_site_real.py` fails when the newest month puts every day in fewer
than three bands, so the re-reading is prompted rather than remembered.

A day past the collection horizon is drawn as no data, never as a quiet day, and
so is every day before the first poll. That distinction is the sibling sites' and
it is not negotiable: the feed shows only what is up now, so an unwatched day is
not a day with nothing on it.

## What the page does not have yet

Deliberate, and each of them is a decision rather than a gap to be filled
without thinking:

- **No routes view.** Ranking routes by notice count is the prototype's headline
  and it is the one most likely to be read as performance, which it is not: a
  route with more trains gets more notices. It wants a denominator that does not
  exist, or a caveat louder than the chart.
- **No feeds and no CSV.** The lift site has both. They are cheap to add and
  they should follow the shape settling down, not lead it.
- **No shards.** The newest month is 79 KB against a 500 KB budget, and a month
  page holds one month whatever the archive grows to. When a month stops
  fitting, the per-disruption records move out the way the lift site moved its
  outages.
- **Nothing says when a disruption ended.** The feed has no resolved field, and
  a notice leaving it means the author took it down. The lift site says "no
  longer listed" and measures the listing; this site shows when a disruption was
  first listed and says nothing about the end, because a delay notice's listing
  is a few hours of an author's attention rather than a measurement of anything.

## The content pass - 2026-09-12

Everything above was written in one sitting and never read back. uisce, esb and
lifts each had a pass over their words after the numbers settled, and the shapes
they arrived at are in their own notes; this is the same pass over this page,
against those three. Nothing here changed what is counted. Corpus: the logs to
2026-09-12 05:01Z, 262 disruptions and 130 capacity notices.

**A day still to come is not a day with no data.** On 12 September the bar drew
eighteen grey cells captioned "no data" for days that had not happened. The three
sibling sites have carried two codes for this from the start - cell 8 "no data
collected for this day", cell 9 "still to come" - and paint them the same grey,
keeping the second out of the key because nobody needs a legend to be told that
tomorrow has not happened. `day_counts` takes the build clock now and marks the
row; `render.EMPTY_LABEL` carries both captions.

**The day caption answered one question twice.** A notice that named nothing
counted under no family at all, and a notice saying "an operational issue"
counted under `unstated`, so a caption could read "7 named no cause at all ... 1
no cause given" - two phrasings of the same answer, in one sentence, from the
page's own internals. They are merged into one count. The distinction is real and
the disruption's own row still carries it as a tag; a reader hovering a day cell
is not asking it. The caption also says "named" once and elides it after, because
a caption is a sentence: "17 listed, 7 named something that went wrong, 6 a
knock-on from another delay, 4 no cause at all".

**The fourth tile said again what the next section says.** It named the month's
most common fault, which is the first row of the ranked panel eight lines below
it. It counts the notices that named nothing instead - 20 of the 105 in
September - which nothing else on the page carried. It was also the one tile
whose value was text, and at 24px bold it set the height of the whole row.

**The bare timestamp moved into the phrase it measures.** The row carried
"11 Sep, 17:00" floating at its top right, explained only by a `title` a touch
screen cannot open. It reads "first listed 11 Sep, 17:00" now, on the line with
the re-wording count, which is where esb put the same thing and for the same
reason. The route moved up into `.where`, which is the heading slot the sibling
rows use, and the minutes into `.when`: "at least 25 minutes late" rather than
"at least +25 min". "Re-worded 1 time" is "re-worded once".

**"No cause given" goes where the notice also named a cause.** Five disruptions
were re-worded between a named fault and "an operational issue", and their rows
carried both tags at once, which reads as the page contradicting itself. The
reading keeps both; the row shows the answer only when it is the whole answer.

**The stale box became the stamp.** `Collected to 2026-09-12 05:01 UTC` and,
under it, a bordered box reading "The newest data here is 17 hours old". The
sibling static pages carry one thing, `Data to <stamp>`, and redden the stamp
past `STALE_AFTER`; the box was a second way of saying it and a local override of
a shared rule. The site.css `.stale` block went with it. The banner says
"September 2026 so far" while the month is the one still collecting, as the
sibling banners do, and the build clock left the footer: a reader cares where the
record stops, not when the page was assembled.

**The footer took the sibling shape.** "Why there are no totals in minutes" and
"Why there is no percentage" were two disclosures defending the page against
questions nobody had asked yet; they are three paragraphs of one
"What this cannot tell you", which is what esb calls its own. "How to read a
disruption" is new and both esb and lifts carry one. The last line ends "not
affiliated with Iarnród Éireann." like all three.

### Rejected

**Showing only the notice's body, as the lift site does.** The rows print Irish
Rail's headline and then the sentence under it, which looked like the same thing
twice. It is not: 232 of the 262 heads are not verbatim inside their own body,
and reading the widest gaps, the head is where "Train held at Clongriffin",
"Platform 1 Connolly", "All services cancelled" and "a bus transfer will operate
between Belfast and Newry" are stated. The lift site can drop the head because a
lift notice's head is "Lift(s) out of order" and nothing else. Both stay.

**An age in words on the banner, as the app pages show.** `freshness()` runs in
the browser against the reader's clock. These pages have no JS but the caption
listener, so the only age they could print is the one true at build time, which
is wrong the moment the page is cached. The stamp is a fact that stays true. Reversed
on 2026-09-20: the first half of this is simply wrong, and the second half was
fixed upstream. § The banner prints an age.

## How this gets published - 2026-09-12

The site had not moved since the manual build of 2026-09-11 20:29Z, with the
data a poll behind it from 05:01Z the next morning. Nothing was broken: the
first two deploys failed before Pages was pointed at Actions and have been fine
since, and the build takes under a second.

**Nothing asks for the build.** `lifts-data/.github/workflows/build-site.yml`
posts one dispatch, to `baz8080/lifts/actions/workflows/pages.yml`, and that is
what keeps the lift site within a minute of the data landing. This repository
reads the same logs and is not on that list, so its only cadence is the two
crons in `pages.yml`, which GitHub runs hours late when it runs them: the
07:20Z one did not fire at all on 2026-09-12.

The fix is a second step in `lifts-data`, the same three lines pointed here:

```yaml
      - env:
          GH_TOKEN: ${{ secrets.SITE_BUILD_TOKEN }}
        run: |
          gh api -X POST \
            repos/baz8080/rail-delays/actions/workflows/pages.yml/dispatches \
            -f ref=main
```

`SITE_BUILD_TOKEN` is a fine-grained token with Actions: write on
`baz8080/lifts`; it needs the same on `baz8080/rail-delays` before that step can
work. Both are owner actions in another repository, so they are not done here.
Until they are, the crons stand and a stale page says so in its own stamp.

Done on 2026-09-20. § Each push starts a build.

## The day bar's colours and words, reviewed - 2026-09-17

A reviewer looking at a build against live data (September 2026, 41 collected
days at review time) found three real problems, none of them the counting.

**"Nothing" and "1 to 3" read as one colour.** `--good` and `--fair` are both
dark, moderately saturated greens at the width a day box actually renders, and
the eye cannot split them apart in a 22px bar. Dropped `--fair` from the run
entirely rather than picking a lighter shade for it: esb's own day cells solve
the same problem the same way, skipping straight from `--good` to `--warning`.

**One band fewer, cut where the corpus splits evenly.** Over the 41 days to
2026-09-17 the daily count is 0 on 6 days and otherwise runs 1 to 25; split
three ways rather than four it is 9 days at 1-3, 14 at 4-9, 12 at 10 or more,
which is as even a three-way split as the corpus offers. The top band stays
open-ended ("10 or more") rather than "10-29" plus a "30+" that has never
fired: nothing in the corpus has reached 30, and a legend entry nothing has
ever painted is a legend entry that lies about what the bar can show.

**"Nothing listed" and "no data" read as the same claim.** Both are "no-word"
sentences about a day, and a reader hovering two adjacent boxes and getting
"nothing listed" then "no data collected for this day" reasonably asked what
the difference was. The no-data caption now names the actual mechanism instead
of repeating "data": "the collector missed this day."

**The hover hint took uisce's exact wording.** "Hover a day for what it held"
became "Hover a day in a bar for its detail," matching uisce's own hint
character for character - there was no reason for a third phrasing of the same
instruction.

**Rejected: printing the count inside each box.** A day box is a few pixels
wide at 31 to a bar; a two-digit count would either be unreadable or force the
bar wider than the card, and no sibling site prints digits in its day cells for
the same reason. The count already reaches the reader through the hover
caption, which was the point of adding the caption listener in the first
place.

## More words read back, from a live review - 2026-09-17

The same review pass caught four more with a specific fix each.

**The header repeated the footer.** "and what each one said went wrong" on the
header's sub line said the same thing the row cards already say, in the first
sentence a reader hits. Dropped; the sub line now names only what the notices
are.

**The disclosure's shape didn't match its sibling.** "A notice going up is the
only signal there is" stood alone; lifts pairs it with what a notice's absence
means, in one sentence: "A notice going up is the only signal, and a notice
coming down is the only other one." Taking the pairing without also taking
lifts' claim that a disruption "ends" when its notice does: this site does not
track an end at all (see "Nothing says when a disruption ended" above), so the
second sentence stays "a notice leaving it just means the author took it down,"
not "an outage ends here."

**Two footer links pointed at a feed nobody asked to read from here.**
"Collected data" and "Lift outages" left the footer; "Source code" is what a
reader of an independent site wants next to "not affiliated," and the other
two repeated what "How this measures" already says in prose.

**"Cell" only ever appears in this family's code and notes, never to a
reader.** None of uisce, esb or lifts names the day square for a reader either
- they only say "Hover a day...". "One cell a day" became "One box a day."

## Hovering did nothing - 2026-09-17

A reviewer hovered a day box on the live preview and got nothing. Two separate
bugs, not one:

**`bindDayCaption()` was never called.** `caption.js` only defines the
function; something has to invoke it. esb, lifts and uisce all call it at the
bottom of their own script tag. This page inlined the script and stopped
there, so the listener was never attached - not since the caption feature was
added, on any build this site has ever shipped.

**The bar and its caption had no shared host.** `bindDayCaption`'s handler
does `cell.closest(".row, .card")` to find the day box's own `.daycap`, the
same way lifts wraps a month's bar and its caption in one `<div class="card">`.
Here the bar, the caption line and the legend sat as bare siblings of `<main>`,
so `closest` found nothing and the assignment silently did nothing even once
the call was added.

Fixed both: `bindDayCaption();` runs after the inlined script, and the bar,
`.daycap` and legend are wrapped in one `<div class="card">`. Verified by
dispatching a synthetic `pointerover` at a built page in headless Chromium and
reading the `.daycap` text back, not by re-reading the markup - which is how
the second bug was missed the first time a reply here claimed hovering worked.
`TheHoverCaptionActuallyFires` pins both: the script calls what it defines, and
exactly one `</div>` sits between the bar opening and the caption div, so a
future edit that pulls them apart again fails a test instead of a reader.

## The day caption stopped naming families - 2026-09-17

A reviewer called the caption "awful" on sight: "16 listed, 5 named planned
works, 5 no cause at all, 4 something that went wrong, 3 a knock-on from
another delay" is a sentence built for someone auditing the model, not a
reader hovering a box. It also invited the exact question it got: the parts
summed to 17 against a total of 16, which is documented and correct (a
disruption naming a fault and its own knock-on counts in both families, "The
day bar" above) but reads as a mistake to anyone who has not read that note.

The caption is now the count alone: "16 disruptions". The breakdown was never
the only place that information lived - each disruption's own row already
carries its cause - so nothing is lost, only a sentence that was answering a
question a box hover does not need to answer. `FAMILY_LABEL` left `render.py`
with it: nothing else read it.

Two more words changed on the same pass. "Every day of September 2026" became
"September 2026" - the tabs above it and the banner both already say the
month, and the heading did not need a fourth restatement in three words.
"Hover a day in a bar for its detail," which had matched uisce's own hint
character for character since the last review, was pointed back to plainer
words: "Hover over a day for details."

## The knock-on chip shortened - 2026-09-17

"Knock-on from an earlier service" became "Knock-on delay" on the same review
pass. The longer form said the same thing the row's own words already say
around it ("a knock-on from another delay" in the day caption before it was
simplified, "Howth to Greystones ... at least 10 minutes late" beside it now);
the chip only needs to name the category, the way "Signalling fault" and
"Level crossing issue" do. `delay_cause.model.LABEL` is the one place the
string lives - the golden fixture pins category keys, not display text, so
nothing there needed regenerating.

## The disruption list paged client-side - 2026-09-17

A reviewer scrolling September's 161 rows called it too much detail on one
page. Server-side pages (like the month archive itself) were the obvious
alternative and were rejected for the same reason esb and uisce reject a count
floor on their own full listings: "if a bound is needed again, make it a byte
budget," and this repository already has one (`BUDGET_BYTES`). Splitting the
list into `m/2026-09-p2.html` and so on would multiply pages forever and give
every row two URLs depending on which page it landed on this month.

`PAGE_SIZE` (10, changed from an initial 20 on a follow-up review) chunks the
sorted list into `.page` divs at render time, all
of them shipped in the same file inside the existing budget - nothing new is
fetched. Page 1 renders visible and the rest `hidden`; a small script
(`pageDelays()`, beside the existing caption listener) moves the boundary on
click. A reader with JS disabled still gets the newest page rather than nothing,
which is why the split happens in Python and not by hiding everything and
waiting for a script to reveal page 1. Verified by dispatching a real click at
a built page in headless Chromium and reading back which page moved to
`hidden` and which did not, the same way the hover fix was checked - a
"looks right" markup read is not evidence here.

Not corpus-derived like the day bands: 20 is a plain readability choice, and
says so in the code rather than pretending otherwise.

### Find-in-page reaches the hidden pages - 2026-10-02

The script's comment said plain `hidden` left an unclicked page searchable. It
did not: a perf audit on 2026-10-02 found `window.find` matched nothing on a
hidden page, because `hidden` is `display: none` and the find bar cannot reach
into that. Pages after the first now render `hidden="until-found"`, which the
browser hides with `content-visibility: hidden` and reveals itself when
find-in-page or a link lands inside, firing `beforematch` first. `pageDelays()`
listens for it and moves the pager there (label, buttons, and the page it
leaves going back to `until-found`), without the scroll a click makes, since
the browser scrolls there itself. statusui's `[hidden]` rule leaves `until-found`
out since 2026-10-02, or its `!important` would have hidden these pages from
the find all over again.

Checked in headless Chromium on September (32 pages): a text-fragment link to
"first listed 28 Sep, 12:30" on page 3 opened page 3, the pager read "Page 3 of
32" and page 1 went back to `until-found`; Older and Newer then carried on from
page 3. A browser without `until-found` treats the attribute as plain `hidden`,
which is where every browser was before.

## Two chips got shorter - 2026-09-17

"Knock-on from an earlier service" and "Passenger issue, including illness"
both repeated words already sitting next to them in the row (the minutes
badge, the quoted notice text) and became "Knock-on delay" and "Passenger
issue". "Incident on the line, not specified" lost its qualifier too, once
checked against the 41 causes the category reads: none of them names what the
incident was, only sometimes where or when, so the category was never
specific and does not need to say so - the quoted notice underneath already
carries whatever the notice itself commits to. The refusal to decode what
"incident" is standing in for (`notes/cause-reading.md`, "What the reader
refuses to say") is unchanged; only the label's own wording moved.

## "How a cause is read" left the page - 2026-09-17

The footer carried a fourth disclosure summarising the same ground
`notes/cause-reading.md` already covers in full, with the actual counts and
the rejected alternatives the page's short version could not carry. A
reviewer pointed out the duplication: the methodology belongs in the repo's
own file, not restated in miniature on every build. Dropped; nothing on the
page reads it, and the footer's three disclosures are "What this measures",
"How to read a disruption" and "What this cannot tell you".

## "What this cannot tell you" left the page too - 2026-09-17

Dropped on the same pass and for the same reason: its three paragraphs (no
summed minutes, no percentage, no measured end) restate what `notes/site.md`
already carries in full under "The minutes are never added up" and "No
denominator", with the numbers this shorter version could not fit. The
underlying decisions are unchanged - still no percentage anywhere on the page,
still no summed minutes - only the on-page explanation of them is gone.
`test_the_footer_says_why` went with it; `test_nothing_above_the_footer_states_a_percentage`
still holds the actual guarantee.

## The footer lost the rest of its disclosures - 2026-09-17

Same reviewer, same pass, two more: "What this measures" (the feed, the
fold-notices-into-one-event rule, the reduced-capacity exclusion) and the
bold "A notice going up..." paragraph both went, "nobody cares" for the
second. Between this and the two disclosures above, the footer is down to
"How to read a disruption" and the source-code line.

Two things moved with them. The only remaining link to the sibling lift site
was inside "What this measures" ("published there"); the page now names
`baz8080/lifts` nowhere; a reader wants the source code, which is still
linked, or nothing further. `render.py`'s `start_day`/`START` marker had no
other reader once its one use (the collection-start date, printed inside the
removed disclosure) was gone, so it left `month_page` rather than compute a
value nothing prints.

All of it still lives in `notes/site.md` and `CLAUDE.md`, in more depth than
any footer copy could carry - the "How this measures" reasoning is the same
ground `notes/site.md`'s main sections above already cover with the counts.

## "Newest first" and the capacity count shortened - 2026-09-17

"Newest first, by when Irish Rail first listed the notice. Irish Rail listed
another 142 trains as having reduced capacity this month, which is a notice
about the seating rather than about a train running late. Those are counted
nowhere on this page." became "Newest first. 142 trains had reduced capacity,
but they are not counted as a delay." on the same live review. The dropped
clause ("by when Irish Rail first listed the notice") is still true of every
row underneath it; nothing reads it back out except this one sentence, so the
list's own dates carry it now. The capacity fact itself stays, in six words
instead of twenty-six.

## Four more trims, and one word fixed - 2026-09-17

Same live review, same pattern: shorter where the words repeated something
next to them. "What each notice said went wrong, in its own words. A notice
blaming another delay is counted in the tiles above but not ranked here:
another delay is not a thing that went wrong." became "What each notice said
went wrong. Blaming another delay doesn't count here." The tiles' own labels
shortened too - "named something that went wrong" to "named a cause" (this
tile is origin-family only, so the word is accurate here in a way it would
not be for the family label the content pass deliberately avoided earlier),
"named no cause at all" to "named no cause" - and the legend dropped "listed"
from every band ("nothing", "1 to 3", "4 to 9", "10 or more"), leaving the
hover caption's own "nothing listed" alone since nobody asked about that one.

One of these was a mistake catching a mistake: the capacity sentence added
two reviews ago said "not counted as a delay," reintroducing the one word
this whole family of pages avoids on purpose (`notes/site.md` § What counts
as a disruption - the subject is disruption, not the word "delay"). Caught by
the same reviewer pointing at the word itself. Fixed to "not counted as a
disruption."

## The banner prints an age - 2026-09-20

`Data to 2026-09-17 05:01 UTC` asks a reader to know the time in UTC before it
answers the only question they had, which is whether the page is current. It
reads `Updated 44 minutes ago` now, from statusui's `freshness()`, which is
what esb's and lifts' app pages have shown all along. Issue #3.

**The rejection above was wrong on its facts.** It said the only age this page
could print was the one true at build time. `freshness()` measures against
`Date.now()` in the browser, so it is right on a page served from a cache a
week later; that argument never held. The cost was real, though: statusui
shipped either the caption listener alone or the whole 15 KB app bundle, and
15 KB for one function is not a trade this page makes.

**So the bundle was split rather than taken whole.** `freshness.js` upstream is
that function and the two helpers only it calls, `num` and `plural`, behind a
`<!--UI-JS-FRESH-->` marker: 1.3 KB rather than 15, on the `caption.js` pattern
that was already there for exactly this. This page takes both markers. lifts'
station pages are the same shape and can take it whenever lifts wants it.

**The stamp stays in the HTML.** It is what a reader with no JS gets, the build
still reddens it past `STALE_AFTER`, and `showAge()` replaces it on every other
read. The two never disagree: both are the newest successful run, one read
against the build clock and one against the reader's.

**The stale sentence is the shared one.** Past ten hours the line reads
"Updated 16 hours ago - the last data build may have failed", where the content
pass had settled on a stamp that says the record is not current without
claiming to know why it is not. This does claim a why, hedged, and the hedge is
the upstream function's own reasoning: the page cannot tell a stalled build
from a stalled collector, so "may have failed" is a reading the reader can act
on. Taken as it stands, because a shared function that grows a per-site wording
parameter is the thing the design layer exists to prevent, and because on this
site both candidates are real - the collector is in another repository and the
build has no dispatch (§ How this gets published).

**The threshold had to be cut a second time.** `STALE_AFTER` is ten hours and
its own comment says what that measures: how far the data may lag *the build*.
Handing the same number to `freshness()` re-points it at the reader's clock,
and this is the one site in the family where the two are far apart, because
nothing dispatches this build (§ How this gets published). The crons are 07:20
and 14:20, so the widest healthy gap between builds is 17 hours, on top of the
seven the data can already be behind when one runs. At ten hours every reader
arriving in the evening would have been told the build may have failed, on a
healthy site. `STALE_TO_READER` is 24 hours, which every healthy cycle fits
inside and a missed push or a missed build does not. The reddened stamp keeps
the ten: it is asked at build time, where ten is still the right question.
Found by a review pass, not by a test, because both numbers were plausible.
Back to ten on 2026-12-22, once every push started a build. § Each push starts a build.

**A redeclaration guard came with it.** The page's own script calls into three
shared names now, and this repository never had the test the other three
consumers have: that nothing it declares is in `statusui.js_globals()`. It asks
that function rather than reading the inlined text, because the bundle is three
files and this page takes two of them, so reading what arrived would only ever
check the names it already has. Confirmed by declaring `num` in the page's own
block and watching it fail.

Rejected: **the age beside the stamp**, "Data to 2026-09-17 05:01 UTC (44
minutes ago)". The content pass removed a second way of saying the same thing
when the stale box became the stamp; this would put it back.

Rejected: **a copy of `freshness()` in this site's inline block.** It is a short
function, but the twelve node cases that pin its boundaries - the clock running
fast, the rounding that never understates, the stale cut at the exact minute -
are upstream where there is a node to run them. A copy here would be untested
on all three, and lifts' station pages want the same function, so the copy
would get copied.

## The minutes badge folded into the row's sentence - 2026-09-20

Issue #4 asked whether the `.when` "at least N minutes late" badge earns its
place, since the figure is usually already in the notice quoted underneath it.
It argued that it does, "the same reason esb and lifts give minutes their own
badge rather than only stating them in a quoted sentence". That reason is not
true, in either direction.

**esb removed this exact span.** `baz8080/esb` `notes/design-alignment.md`
§ The outage row stopped reading like a database row: `span.when` was "named as
the worst of it. Sometimes present, sometimes not, never adding clarity",
carrying a number "disconnected from the timestamp it measured, and blank on 40%
of rows". It moved into the phrase naming what it measures, and
`tests/test_site_model.py:1108` pins `assertNotIn('class="when"', html)` there.

**lifts keeps `.when`, and its figure is derived.** `lift_site/render.py:462`
emits "listed 3 h 20 min so far", a span worked out from the site's own
sightings. A lift notice never states it, so that badge repeats nothing. This
page's badge quotes Irish Rail back at itself, which is the opposite case.

**The number is already on the row.** Of the 492 notices pinned in
`tests/fixtures/delay-cause-golden.json`, 222 carry a minute figure, and in 222
of those 222 the badge's exact number is already visible in the displayed head
(187) or body (205). Within a single wording the badge has never once supplied a
number the prose lacks.

Across wordings it sometimes does, because `group` takes `max(figures)` while
the row quotes the latest. On the corpus to 2026-09-20 11:02Z, 346 disruptions,
199 of them carrying a figure and 147 (42%, esb's number almost exactly) not:

| | |
|---|---:|
| badge repeats the latest wording exactly | 179 |
| notice eased from its peak, badge says more | 12 |
| latest wording dropped its figure, badge is the only one | 8 |
| notice grew, badge says more | 0 |

**The growth case the issue named cannot happen.** It offered "a disruption that
grew from +25 to +90 shows at least 90, which the currently-displayed latest
wording alone would not say", counted at 17. A notice that grew to +90 says +90
in its own latest wording, so the badge repeats it; the count is zero. The two
real cases are the ones the issue did not name, and they are the ones
`model.py` already documents: Limerick Junction to Thurles reading 60, 60, 34,
34, 30, and the signalling failure reading 25, 60, 80, 90, 50, 50, 30.

**Settled: the badge goes, the figure stays, in the `.sum` line.** 20 rows of
346 is thin ground for a span at the end of every row, but it is the only place
the worst-rather-than-newest rule above is expressed, so the clause joins the
phrase that already carries the disruption's provenance: "first listed 11 Sep,
17:00 · re-worded 3 times while it was listed, last at 14:20 · at least 90
minutes late". The model is untouched. The footer's "How to read a disruption"
already says the entry carries the worst figure the notice ever claimed, so
nothing on the page needed rewording.

### Rejected

**Leaving it as is.** The sibling precedent it was defended with points the
other way, and the specific complaint esb acted on - blank on 40% of rows - is
worse here at 42%.

**Dropping the figure altogether**, the issue's second option. It reads as
removing a repetition and is not: on 20 rows the quoted text is the eased or
silent wording, so the page would print 30 where the disruption reached 90. That
reverses "worst rather than newest" at the presentation layer while leaving it
in the model, and `Disruption.minutes` would have had no reader left.

**Showing the badge only where it disagrees with the quoted text**, the issue's
third option. "Sometimes present, sometimes not" is the exact fault esb pulled
the span for, and a reader cannot decode what the absence means. It would also
need new copy to say "this row's badge says more than its words do", on a page
that spent four reviews removing copy.

**Qualifying the clause "at least 90 minutes late at its worst".** Three words
on all 199 figure-carrying rows to pre-empt a question 20 of them raise, when
the footer answers it already.

## The age is swapped in under the banner - 2026-10-02

`showAge()` ran at the end of the body. Past 24 hours `freshness()` replaces
the one-line stamp with "Updated 4 days ago - the last data build may have
failed", which wraps inside the banner, and a browser that paints before the
parser has reached the end of the body shows the stamp first and then moves
everything under the banner down. The page is otherwise server-rendered, so
this one line is the only thing that changes after first paint.

Lab, Chromium on the harness's two profiles (412x915 phone at DPR 2.625 and
1366x768 desktop), cache off, 1.6 Mbps and 150 ms RTT, 4x CPU, the full-month
page `m/2026-09.html` (167 KB, 20 KB gzipped). "Stale" is the built page with
`data-observed` backdated to four days before the reader's clock, which is what
a reader of a stalled site sees. Before is five runs, after is nine:

| CLS | before | after |
|---|---|---|
| stale, phone | 0.107 | 0 |
| stale, desktop | 0.078 | 0 |
| fresh, phone | 0.0007 | 0 |
| fresh, desktop | 0.0002 | 0 |

The stale 25 KB index shifts in 3 of 5 runs on either profile, because whether
it does depends on whether the browser paints a partial document first; after,
none of nine does. LCP is unchanged within run-to-run noise, 260 to 350 ms on
both pages.

The `<!--UI-JS-FRESH-->` marker and `showAge()` now sit in an inline script
directly after the banner, so the text is replaced before anything below it is
parsed, let alone painted. A reader with no JavaScript still gets the stamp, and
the redeclaration guard now reads every inline block, since "the last chunk
after a marker" is no longer where the page's own functions are. This costs 12
bytes gzipped on the index.

The same change moves the statusui pin by hand (this site is not in
`rollout.sh` yet), to 7b24623 after the two review rounds upstream, which strips
the comments from the inlined CSS and JS: the index went from 31.4 KB to 25.4 KB
raw and 9.3 KB to 6.6 KB gzipped, the month page from 172.4 KB to 163.2 KB raw
and 22.7 KB to 19.8 KB gzipped.

Rejected:

- **The skeleton gate the app sites got** (`<!--UI-WAIT-->` and `data-wait`).
  There is no skeleton: the page is rendered at build and nothing above the
  fold waits on data, so the gate would hold back content for no shift.
- **Printing the age in the HTML at build.** The build's clock is not the
  reader's, and that is the point of `freshness()` and of `STALE_TO_READER`
  (§ The banner prints an age); a page served from a cache a week later would
  say "4 hours ago".
- **Leaving `showAge()` where it was.** Correct on a fast connection and a small
  page, which is how it went unnoticed, and wrong on exactly the stalled site
  where the sentence is long enough to wrap.

## Each push starts a build (2026-12-22)

`lifts-data` has started this site's build on every push since 2026-09-20. The
workflow comment, `CLAUDE.md` and the reader's stale warning still assumed that
nothing did.

Measured over the 299 gaps between builds from 2026-11-04 to 2026-12-22, with the
data's age counted from the push it came from. On a healthy day the data was never
more than 6.4 hours old. A push can be half an hour behind the last poll, so the
real limit is about seven hours. The data got older than that once, on 2026-11-09,
when it reached 11.2 hours. The 18:20Z push failed to start a build, and the 23:27Z
cron picked it up.

**The reader's warning now shows at 10 hours instead of 24.** That is the build's
own `STALE_AFTER`, and the same as esb and lifts. `STALE_TO_READER` is gone. At 24
hours the November failure showed no warning. At 10 it would have shown one for
about the last hour.

Keeping 24 was turned down. It was chosen because of a 17-hour gap between crons,
and the crons are now only a fallback. If pushes stop starting the builds, the
limit should go back up.

## The day row says which kind of day it is (2026-12-31)

Measured, from the code quality review of December 2026. A day is watched,
missed or still to come. `model.DayRow` now says which in `status`, and has a
`total`. Before, the row was a dict with `counts: None`, `total: None` and a
`future` flag. The caption, the bar and `band(None)` each worked out the kind of
day again.

The family breakdown is gone from the row too. No page had read it since the
caption stopped naming families on 2026-09-17. "The day bar" still applies if a
breakdown is ever shown again. A disruption can count in two families, so never
add them up.

`day_counts` needs `now`. Without it, every day after the horizon read as missed
by the collector. Only tests left it out. `data-page` is gone from the list's
pages. No script, stylesheet or test read it. `render.EMPTY_LABEL` is now
`UNWATCHED_LABEL`, beside `UNWATCHED_CODE`.

The site was built from `lifts-data` on two fixed dates. 31 December is still to
come in one and missed in the other. 2 of 7 files are byte-identical. The 5
pages differ only by `data-page` and the pager's script. In Chromium the pager
shows the same pages and scrolls on the same clicks.
