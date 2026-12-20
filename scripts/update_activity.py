"""Produce a contribution calendar and weekly activity chart from the public profile."""

from collections import defaultdict
from datetime import date, timedelta
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen


OWNER = "Kushalrock"
ROOT = Path(__file__).resolve().parent.parent
BG = "#151d24"
INK = "#f3e2c4"
MUTED = "#b6bea9"
BRASS = "#c7a060"
RULE = "#504d43"
LEVELS = ("#283239", "#4b5143", "#80845e", "#ba965b", "#e2b873")


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip = None
        self.tooltip_text = []

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        if tag == "td" and "data-date" in values and "data-level" in values:
            self.cells[values["id"]] = (date.fromisoformat(values["data-date"]), int(values["data-level"]))
        if tag == "tool-tip" and values.get("for", "").startswith("contribution-day-"):
            self.tooltip = values["for"]
            self.tooltip_text = []

    def handle_data(self, data):
        if self.tooltip:
            self.tooltip_text.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.tooltip:
            content = " ".join("".join(self.tooltip_text).split())
            match = re.match(r"(No|[\d,]+) contributions?\b", content)
            if match:
                count = match.group(1)
                self.counts[self.tooltip] = 0 if count == "No" else int(count.replace(",", ""))
            self.tooltip = None


def get_days():
    request = Request(f"https://github.com/users/{OWNER}/contributions", headers={
        "User-Agent": "GitHub profile activity visualization",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html",
    })
    with urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8")
    parser = CalendarParser()
    parser.feed(html)
    if len(parser.cells) < 350 or set(parser.cells) != set(parser.counts):
        raise RuntimeError("The public calendar is incomplete; retain the previous visualization.")
    days = sorted((day, level, parser.counts[key]) for key, (day, level) in parser.cells.items())
    if any(right[0] - left[0] != timedelta(days=1) for left, right in zip(days, days[1:])):
        raise RuntimeError("Dates in the public calendar are incomplete or duplicated.")
    if any(level not in range(5) or (level == 0) != (count == 0) for _, level, count in days):
        raise RuntimeError("Unexpected calendar intensity or count.")
    summary = re.search(r'id="js-contribution-activity-description"[^>]*>\s*([\d,]+)\s+contributions?', html)
    if not summary:
        raise RuntimeError("The public profile contribution summary is missing.")
    return days, int(summary.group(1).replace(",", ""))


def label(x, y, value, size=15, color=MUTED, weight="normal"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>'


def rect(x, y, width, height, fill, radius=0):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}"/>'


def render(days, profile_total):
    first, last = days[0][0], days[-1][0]
    first_week = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks = defaultdict(int)
    streak = longest = 0
    for day, _, count in days:
        weeks[(day - first_week).days // 7] += count
        streak = streak + 1 if count else 0
        longest = max(longest, streak)
    total = sum(count for _, _, count in days)
    active = sum(count > 0 for _, _, count in days)
    columns = max(weeks) + 1
    stride = 14
    x0 = 44
    y0 = 151
    baseline = 326
    peak = max(weeks.values(), default=0)
    items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="365" viewBox="0 0 820 365" role="img" aria-labelledby="title desc" font-family="ui-monospace, SFMono-Regular, Consolas, monospace">',
             '<title id="title">A year of contributions</title>',
             f'<desc id="desc">GitHub profile summary: {profile_total:,} contributions. The daily cells contain {total:,} contributions across {active} active days, with a longest streak of {longest} days. Daily heatmap and weekly activity from {first} through {last}.</desc>',
             rect(0, 0, 820, 365, BG, 5),
             '<rect x="6" y="6" width="808" height="353" rx="3" fill="none" stroke="#78654c"/>',
             rect(26, 21, 5, 18, BRASS), label(41, 36, "A year of contributions", 21, INK, "bold"),
             label(26, 59, f"{first:%d %b %Y} — {last:%d %b %Y}", 13),
             rect(26, 72, 768, 1, RULE)]

    for x, value, title in ((26, f"{profile_total:,}", "profile contributions"), (287, active, "active days"), (548, longest, "longest streak / days")):
        items.extend([label(x, 103, value, 27, INK, "bold"), label(x, 122, title, 13)])

    previous_month = None
    for day, level, count in days:
        column = (day - first_week).days // 7
        row = (day.weekday() + 1) % 7
        x = x0 + column * stride
        y = y0 + row * stride
        if day.month != previous_month and (day.day == 1 or previous_month is None):
            if column < columns - 2 and (day.day <= 14 or previous_month is not None):
                items.append(label(x, 143, day.strftime("%b"), 11))
            previous_month = day.month
        items.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{LEVELS[level]}"><title>{day:%d %b %Y}: {count} contributions</title></rect>')

    for row, day_name in ((1, "M"), (3, "W"), (5, "F")):
        items.append(label(26, y0 + row * stride + 10, day_name, 11))
    items.append(label(26, 270, "Weekly activity", 14, INK, "bold"))
    items.append(label(633, 270, f"Peak week / {peak:,}", 12))
    items.append(rect(x0, baseline, columns * stride - 3, 1, RULE))
    for column, count in sorted(weeks.items()):
        if count:
            height = max(2, round(42 * count / peak))
            items.append(rect(x0 + column * stride, baseline - height, 11, height, BRASS, 1))
    items.append(label(26, 346, f"Public calendar / {total:,} plotted", 12))
    items.append(label(632, 346, "Less", 12))
    for index, color in enumerate(LEVELS):
        items.append(rect(675 + index * 14, 335, 11, 11, color, 2))
    items.append(label(747, 346, "More", 12))
    items.append('</svg>')
    return "\n".join(items) + "\n"


if __name__ == "__main__":
    days, profile_total = get_days()
    (ROOT / "assets" / "activity.svg").write_text(render(days, profile_total), encoding="utf-8")
    print(f"Rendered {len(days)} days, {sum(day[2] for day in days):,} plotted contributions, {profile_total:,} profile contributions.")
