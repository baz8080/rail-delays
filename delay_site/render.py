"""Emit the static site.

One page per month: the newest is `index.html` and every earlier one is
`m/<month_key>.html`. That is what keeps the first download flat as the archive grows -
a reader arriving cold gets one month, never the corpus - and it is the same
reason the sibling lift site shards its outages per station.

Everything is rendered here, in Python. The page's script is two pieces of
statusui, the day-cell caption listener and the data-age line, so there is no
data file to fetch and nothing to wait for; the month tabs are ordinary links.
"""

from __future__ import annotations

import html
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import statusui

from delay_cause import CONSEQUENCE, LABEL, PROXIMATE, UNSTATED
from delay_cause.text import readable

from . import model

BASE_URL = "https://baz8080.github.io/rail-delays"

TEMPLATES = Path(__file__).parent
SITE_HTML = TEMPLATES / "site.html"
SITE_CSS = TEMPLATES / "site.css"

PAGE_SIZE = 10

# Corpus-derived cuts (9 days at 1-3, 14 at 4-9, 12 at 10+). Open-ended top
# band: nothing has reached 30, so "30+" would be a legend entry that never paints.
BANDS = ((1, "0"), (4, "1"), (10, "2"))
OVER_BAND = "3"
NO_DATA = "8"
FUTURE = "9"

BAND_LABEL = {
    "0": "nothing",
    "1": "1 to 3",
    "2": "4 to 9",
    OVER_BAND: "10 or more",
    NO_DATA: "no data",
}

UNWATCHED_CODE = {model.MISSED: NO_DATA, model.STILL_TO_COME: FUTURE}

# A missed day names the collector: "no data" read like "nothing listed".
UNWATCHED_LABEL = {
    model.MISSED: "the collector missed this day",
    model.STILL_TO_COME: "still to come",
}


month_label = statusui.month_label


def band(count):
    """The day-cell code for a watched day's disruption count."""
    for limit, code in BANDS:
        if count < limit:
            return code
    return OVER_BAND


def _esc(value):
    return html.escape(value or "", quote=True)


def _dublin(when):
    return when.astimezone(model.DUBLIN)


def _short(when):
    return _dublin(when).strftime("%Y-%m-%dT%H:%M")


def day_caption(row):
    """A plain count, not a family breakdown - a fault and its own knock-on
    would count in both and could say more than the total."""
    if row.status != model.WATCHED:
        return UNWATCHED_LABEL[row.status]
    if not row.total:
        return "nothing listed"
    return f"{row.total} disruption" + ("" if row.total == 1 else "s")


def day_code(row):
    if row.status != model.WATCHED:
        return UNWATCHED_CODE[row.status]
    return band(row.total)


def day_bar(rows):
    cells = []
    for row in rows:
        caption = f"{statusui.fmt_day(row.day)}: {day_caption(row)}"
        cells.append(f'<i class="b{day_code(row)}" data-cap="{_esc(caption)}"></i>')
    return "".join(cells)


def legend():
    return "".join(
        f'<span><i class="b{code}"></i>{_esc(BAND_LABEL[code])}</span>' for code in ("0", "1", "2", OVER_BAND, NO_DATA)
    )


def tiles(disruptions):
    """The fourth counts disruptions naming no cause, not the month's
    most-named fault (that's the ranked panel below). None of the four
    partition the month - a fault and its own knock-on count in both the
    second and third."""
    named = sum(1 for d in disruptions if d.origins)
    knock_on = sum(1 for d in disruptions if CONSEQUENCE in d.families)
    silent = sum(1 for d in disruptions if not (set(d.families) - {UNSTATED}))
    values = [
        (len(disruptions), "disruptions listed"),
        (named, "named a cause"),
        (knock_on, "blamed congestion or an earlier service"),
        (silent, "named no cause"),
    ]
    return "".join(
        f'<div class="tile"><div class="v">{value}</div><div class="k">{_esc(key)}</div></div>' for value, key in values
    )


def routes_named(disruptions):
    return len({d.route for d in disruptions if d.route != model.UNNAMED_ROUTE})


def origins_panel(disruptions):
    """What the month's notices named, ranked, origins only.

    Consequences are left out of this one on purpose: "the late arrival of an
    incoming service" is not a thing that went wrong, and ranking it beside a
    signalling fault answers a different question. The tile above carries how
    often the feed did that instead.
    """
    counted = Counter(c.category for d in disruptions for c in d.origins)
    if not counted:
        return '<p class="quiet">No notice this month named anything that went wrong.</p>'
    most = counted.most_common(1)[0][1]
    rows = ""
    for category, count in counted.most_common():
        width = max(2, round(count / most * 100))
        rows += (
            '<div class="rank">'
            f'<div class="rname">{_esc(LABEL[category])}</div>'
            f'<div class="bar"><i style="width:{width}%"></i></div>'
            f'<div class="rn">{count}</div>'
            "</div>"
        )
    return rows


def _chip(cause):
    lead = "then " if cause.role != PROXIMATE else ""
    return f'<span class="chip chip-{cause.family}">{lead}{_esc(LABEL[cause.category])}</span>'


def shown_causes(causes):
    """`No cause given` shows only when it's the whole answer - beside a
    real cause it would contradict the page."""
    named = tuple(c for c in causes if c.family != UNSTATED)
    return named or causes


def case(disruption):
    """The time and the figure sit inside the phrase they measure rather than
    floating at the top right: a bare timestamp doesn't say what happened then,
    a `title` tooltip is unopenable on a touch screen, and a figure on its own
    only ever restates the quoted notice, except where that notice eased or
    stopped giving one."""
    chips = "".join(_chip(c) for c in shown_causes(disruption.causes))
    if not chips:
        chips = '<span class="chip chip-none">No cause given</span>'
    bits = [f"first listed {statusui.when(_short(disruption.first_seen))}"]
    if len(disruption.updates) > 1:
        times = len(disruption.updates) - 1
        last = statusui.when(_short(disruption.updates[-1][0]))
        bits.append(
            f"re-worded once while it was listed, at {last}"
            if times == 1
            else f"re-worded {times} times while it was listed, last at {last}"
        )
    if disruption.minutes is not None:
        bits.append(f"at least {disruption.minutes} {'minute' if disruption.minutes == 1 else 'minutes'} late")
    return (
        '<div class="case">'
        '<div class="top">'
        f'<span class="where">{_esc(disruption.route)}</span>{chips}'
        "</div>"
        f'<div class="sum">{_esc(" · ".join(bits))}</div>'
        f'<div class="txt head">{_esc(readable(disruption.head))}</div>'
        f'<div class="txt">{_esc(readable(disruption.text))}</div>'
        "</div>"
    )


def tabs(month_key, months):
    """The month links, relative to the page they sit on."""
    newest_month = months[-1]
    is_newest = month_key == newest_month
    out = ""
    for other in months:
        if other == newest_month:
            href = "index.html" if is_newest else "../index.html"
        else:
            href = f"m/{other}.html" if is_newest else f"{other}.html"
        on = ' class="on"' if other == month_key else ""
        out += f'<a href="{_esc(href)}"{on}>{_esc(month_label(other))}</a>'
    return out


def _page_of_cases(page_disruptions, starts_hidden):
    hidden = ' hidden="until-found"' if starts_hidden else ""
    return f'<div class="page"{hidden}>' + "".join(case(disruption) for disruption in page_disruptions) + "</div>"


def paged_cases(disruptions):
    """Page 1 renders visible, so a reader with no JS still gets the newest
    page; `pageDelays()` moves between the rest, and find-in-page reaches them."""
    ordered = sorted(disruptions, key=lambda d: d.first_seen, reverse=True)
    if not ordered:
        return '<p class="empty">No disruption notice was listed this month.</p>'
    pages = [ordered[i : i + PAGE_SIZE] for i in range(0, len(ordered), PAGE_SIZE)]
    body = "".join(_page_of_cases(page, starts_hidden=page_index > 0) for page_index, page in enumerate(pages))
    if len(pages) < 2:
        return body
    return (
        body + '<div class="pager">'
        '<button type="button" class="prev" disabled>Newer</button>'
        f'<span class="pagenum">Page 1 of {len(pages)}</span>'
        '<button type="button" class="next">Older</button>'
        "</div>"
    )


def month_page(month_key, month_disruptions, corpus, months, now, template, css):
    rows = model.day_counts(month_disruptions, month_key, corpus.horizon, now)
    cases = paged_cases(month_disruptions)
    # The no-JS read. freshness() replaces it in the browser, where the same
    # question can be put to the reader's own clock.
    observed = statusui.stamp(corpus.horizon)
    if now - corpus.horizon > model.STALE_AFTER:
        observed = f'<span class="stale">{observed}</span>'
    routes = routes_named(month_disruptions)
    count = len(month_disruptions)
    capacity = sum(1 for d in corpus.capacity if d.day.strftime("%Y-%m") == month_key)
    capacity_note = (
        f"{capacity} train{'s' if capacity != 1 else ''} had reduced capacity, but "
        f"{'they are' if capacity != 1 else 'it is'} not counted as a disruption."
        if capacity
        else ""
    )
    # A finished month gets a final figure, not "so far".
    so_far = " so far" if month_key == _dublin(corpus.horizon).strftime("%Y-%m") else ""
    headline = (
        f"<b>{_esc(month_label(month_key) + so_far)}:</b> {count} disruption{'s' if count != 1 else ''} listed"
        + (f" across {routes} route{'s' if routes != 1 else ''}" if routes else "")
    )
    return statusui.assemble(
        template,
        {
            "SITE-CSS": css,
            "CANONICAL": f"{BASE_URL}/" if month_key == months[-1] else f"{BASE_URL}/m/{month_key}.html",
            "MONTH": _esc(month_label(month_key)),
            "HEADLINE": headline,
            "META": f"Data to {observed}",
            "OBSERVED": f"{corpus.horizon:%Y-%m-%dT%H:%M:00Z}",
            "STALE-HOURS": f"{model.STALE_AFTER.total_seconds() / 3600:g}",
            "TABS": tabs(month_key, months),
            "TILES": tiles(month_disruptions),
            "BAR": day_bar(rows),
            "LEGEND": legend(),
            "ORIGINS": origins_panel(month_disruptions),
            "CASES": cases,
            "CAPACITY": _esc(capacity_note),
        },
    )


def write(site_dir, corpus, now):
    site_dir = Path(site_dir)
    (site_dir / "m").mkdir(parents=True, exist_ok=True)
    template = SITE_HTML.read_text(encoding="utf-8")
    css = SITE_CSS.read_text(encoding="utf-8")
    months = model.months(corpus.disruptions, corpus.horizon)
    grouped = model.by_month(corpus.disruptions)

    paths = []
    for month_key in months:
        page = month_page(month_key, grouped.get(month_key, []), corpus, months, now, template, css)
        # The newest month is the front page, which the sitemap lists as "".
        sitemap_path = "" if month_key == months[-1] else f"m/{month_key}.html"
        (site_dir / (sitemap_path or "index.html")).write_text(page, encoding="utf-8")
        paths.append(sitemap_path)

    (site_dir / "sitemap.xml").write_text(statusui.sitemap(BASE_URL, paths, now.strftime("%Y-%m-%d")), encoding="utf-8")
    (site_dir / "robots.txt").write_text(statusui.robots(BASE_URL), encoding="utf-8")
    return size_report(site_dir)


def size_report(site_dir):
    """What a reader downloads before they touch anything, as (bytes, text)."""
    return statusui.size_report(site_dir, statusui.INITIAL_BUDGET, "m", "month pages")


def build(data_dir, site_dir, now=None):
    corpus = model.load(data_dir)
    return write(site_dir, corpus, now or datetime.now(tz=UTC))
