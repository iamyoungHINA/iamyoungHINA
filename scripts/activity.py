"""Draw 12 weeks of daily activity from the public GitHub calendar."""

from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen

ACCOUNT = 'iamyoungHINA'
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
DAYS = 12 * 7
# Snapshot of GitHub's My contributions view on 2026-12-16.
# Count repositories with a primary language, excluding unclassified entries.
GO_REPOS = 3
TYPESCRIPT_REPOS = 2
TOTAL_REPOS = GO_REPOS + TYPESCRIPT_REPOS
GO_SHARE = round(100 * GO_REPOS / TOTAL_REPOS)


class Calendar(HTMLParser):
    """Join each calendar cell with its accessible tooltip by ID."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'td' and 'data-date' in attributes:
            self.cells[attributes['id']] = date.fromisoformat(attributes['data-date'])
        if tag == 'tool-tip':
            self.tooltip = attributes.get('for')

    def handle_data(self, text):
        if self.tooltip:
            match = re.match(r'(No|[0-9,]+) contributions? on ', text.strip())
            if match:
                value = match.group(1).replace(',', '')
                self.counts[self.tooltip] = 0 if value == 'No' else int(value)

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.tooltip = None

    def recent_days(self):
        if not self.cells:
            raise ValueError('No contribution calendar found')
        today = max(self.cells.values())
        values = {day: self.counts[key] for key, day in self.cells.items() if key in self.counts}
        days = [today - timedelta(days=i) for i in range(DAYS - 1, -1, -1)]
        if any(day not in values for day in days):
            raise ValueError('Incomplete calendar. Keep the previous chart.')
        return [(day, values[day]) for day in days]


def stats(days):
    counts = [count for _, count in days]
    longest = streak = 0
    for count in counts:
        streak = streak + 1 if count else 0
        longest = max(longest, streak)
    rows = [('Contributions', sum(counts)), ('Active days', sum(n > 0 for n in counts)),
            ('Longest streak', longest), ('Daily high', max(counts))]
    lines = ['<text x="28" y="42" class="title">GitHub Stats</text>']
    for i, (label, value) in enumerate(rows):
        y = 86 + i * 39
        lines.append(f'<text x="28" y="{y}">{label}</text>')
        lines.append(f'<text x="370" y="{y}" class="number" text-anchor="end">{value:,}</text>')
    return '\n'.join(lines)


def languages():
    return f'''<text x="28" y="42" class="title">Languages by Repository</text>
<g transform="translate(95 134)" stroke="black" fill="none">
  <circle r="64"/>
  <circle r="46"/>
  <circle r="55" stroke-width="18" pathLength="100" stroke-dasharray="{GO_SHARE} 100" transform="rotate(-90)"/>
</g>
<text x="95" y="132" class="number" text-anchor="middle">{TOTAL_REPOS}</text>
<text x="95" y="152" class="small" text-anchor="middle">repos</text>
<circle cx="190" cy="111" r="6"/>
<text x="207" y="117">Go</text>
<text x="372" y="117" text-anchor="end" class="number">{GO_SHARE}%</text>
<circle cx="190" cy="154" r="5.5" stroke="black" stroke-width="1.5" fill="white"/>
<text x="207" y="160">TypeScript</text>
<text x="372" y="160" text-anchor="end" class="number">{100 - GO_SHARE}%</text>'''


def activity(days, width):
    peak = max(count for _, count in days)
    start, end = days[0][0], days[-1][0]
    period = f'{start:%d %b %Y} – {end:%d %b %Y}'
    compact = width == 400
    anchor = 'start' if compact else 'end'
    date_x, date_y = (28, 74) if compact else (width - 28, 41)
    baseline = 213 if compact else 188
    points = []
    for i, (_, count) in enumerate(days):
        x = 28 + (width - 56) * i / (len(days) - 1)
        y = baseline - count * 104 / max(1, peak)
        points.append(f'{x:.1f},{y:.1f}')
    path = ' '.join(points)
    lines = ['<text x="28" y="42" class="title">Contribution Activity</text>',
             f'<text x="{date_x}" y="{date_y}" text-anchor="{anchor}" class="small">{period}</text>']
    for y in (baseline - 104, baseline - 52, baseline):
        lines.append(f'<path d="M28 {y}H{width-28}" stroke="black" opacity=".18" stroke-dasharray="3 5"/>')
    lines.append(f'<polyline points="{path}" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>')
    for i in (0, len(days) - 1):
        x, y = points[i].split(',')
        lines.append(f'<circle cx="{x}" cy="{y}" r="3.5"/>')
    return '\n'.join(lines)


def render(days, mobile):
    width, height = (400, 704) if mobile else (800, 450)
    second = '0 230' if mobile else '400 0'
    bottom = 460 if mobile else 230
    divider = 'M0 230H400' if mobile else 'M400 0V230'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<title>GitHub activity · {days[0][0]} – {days[-1][0]}</title>
<style>
  text {{ font: 18px -apple-system, 'Segoe UI', Arial, sans-serif }}
  .title {{ font-size: 21px; font-weight: 650 }}
  .number {{ font: bold 20px Consolas, monospace }}
  .small {{ font: 16px Consolas, monospace }}
</style>
<rect width="{width}" height="{height}" fill="white"/>
<g fill="none" stroke="black" opacity=".26">
  <rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="7"/>
  <path d="{divider}M0 {bottom}H{width}"/>
</g>
<g>{stats(days)}</g>
<g transform="translate({second})">{languages()}</g>
<g transform="translate(0 {bottom})">{activity(days, width)}</g>
</svg>
'''


def update_summary(days):
    readme = ASSETS.parent / 'README.md'
    text = readme.read_text(encoding='utf-8')
    active = sum(count > 0 for _, count in days)
    total = sum(count for _, count in days)
    summary = (f'12 weeks · {total:,} contributions · {active} active days · '
               f'Go {GO_SHARE}% · TypeScript {100 - GO_SHARE}% by repository')
    updated = re.sub(r'alt="12 weeks · [^"]*"', f'alt="{summary}"', text)
    if updated != text:
        readme.write_text(updated, encoding='utf-8')


def update():
    request = Request(f'https://github.com/users/{ACCOUNT}/contributions',
                      headers={'Accept-Language': 'en-US', 'User-Agent': 'GitHub-Profile-Worldline'})
    calendar = Calendar()
    with urlopen(request, timeout=30) as response:
        calendar.feed(response.read().decode('utf-8'))
    calendar.close()
    days = calendar.recent_days()
    ASSETS.mkdir(exist_ok=True)
    for filename, mobile in [('activity.svg', False), ('mobile.svg', True)]:
        (ASSETS / filename).write_text(render(days, mobile), encoding='utf-8')
    update_summary(days)


if __name__ == '__main__':
    update()
