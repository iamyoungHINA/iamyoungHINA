"""Draw 12 weeks of daily activity from the public GitHub calendar."""

from datetime import date, timedelta
from hashlib import sha256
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


def longest_run(days):
    longest = streak = start = 0
    for i, (_, count) in enumerate(days):
        streak = streak + 1 if count else 0
        if streak > longest:
            longest = streak
            start = i - streak + 1
    return range(start, start + longest)


def stats(days):
    counts = [count for _, count in days]
    rows = [('Contributions', sum(counts)), ('Active days', sum(n > 0 for n in counts)),
            ('Longest streak', len(longest_run(days))), ('Daily high', max(counts))]
    lines = ['<text x="28" y="42" class="title">GitHub Stats</text>']
    for i, (label, value) in enumerate(rows):
        y = 86 + i * 39
        lines.append(f'''<g class="row stat-{i}" tabindex="0" style="animation-delay:{i*75}ms">
  <rect x="14" y="{y-24}" width="372" height="36" rx="5" fill="transparent"/>
  <text x="28" y="{y}">{label}</text>
  <text x="370" y="{y}" class="number" text-anchor="end">{value:,}</text>
</g>''')
    return '\n'.join(lines)


def languages():
    return f'''<text x="28" y="42" class="title">Languages by Repository</text>
<g transform="translate(95 134) rotate(-90)" stroke="black" fill="none">
  <circle class="ring-outline" r="55" stroke-width="19"/>
  <circle class="ts-arc" r="55" stroke-width="17" stroke="white"/>
  <circle class="go-arc" r="55" stroke-width="19" pathLength="100" stroke-dasharray="{GO_SHARE} 100"/>
</g>
<g class="number" text-anchor="middle">
  <text x="95" y="132" class="number overall">{TOTAL_REPOS}</text>
  <text x="95" y="132" class="number go-count">{GO_REPOS}</text>
  <text x="95" y="132" class="number ts-count">{TYPESCRIPT_REPOS}</text>
</g>
<text x="95" y="152" class="small" text-anchor="middle">repos</text>
<g class="lang go" tabindex="0" aria-label="Go, {GO_REPOS} repositories">
  <rect x="175" y="92" width="210" height="40" rx="5" fill="transparent"/>
  <circle cx="190" cy="111" r="6"/>
  <text x="207" y="117">Go</text>
  <text x="372" y="117" text-anchor="end" class="number">{GO_SHARE}%</text>
</g>
<g class="lang ts" tabindex="0" aria-label="TypeScript, {TYPESCRIPT_REPOS} repositories">
  <rect x="175" y="135" width="210" height="40" rx="5" fill="transparent"/>
  <circle cx="190" cy="154" r="5.5" stroke="black" stroke-width="1.5" fill="white"/>
  <text x="207" y="160">TypeScript</text>
  <text x="372" y="160" text-anchor="end" class="number">{100 - GO_SHARE}%</text>
</g>'''


def activity(days, width, interactive):
    peak = max(count for _, count in days)
    start, end = days[0][0], days[-1][0]
    period = f'{start:%d %b %Y} – {end:%d %b %Y}'
    compact = width == 400
    anchor = 'start' if compact else 'end'
    date_x, date_y = (28, 74) if compact else (width - 28, 41)
    baseline = 213 if compact else 188
    step = (width - 56) / (len(days) - 1)
    points = []
    for i, (_, count) in enumerate(days):
        x = 28 + step * i
        y = baseline - count * 104 / max(1, peak)
        points.append((round(x, 1), round(y, 1)))
    path = ' '.join(f'{x},{y}' for x, y in points)
    lines = ['<text x="28" y="42" class="title">Contribution Activity</text>',
             f'<text x="{date_x}" y="{date_y}" text-anchor="{anchor}" class="small period">{period}</text>']
    if not interactive:
        # A small open icon marks the linked version of the card on GitHub.
        lines.append('<path d="M263 40l12-12m-10 0h10v10" stroke="black" stroke-width="1.7" fill="none"/>')
    for y in (baseline - 104, baseline - 52, baseline):
        lines.append(f'<path d="M28 {y}H{width-28}" stroke="black" opacity=".18" stroke-dasharray="3 5"/>')
    lines.append(f'<polyline class="trace" points="{path}" pathLength="1" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>')
    x, y = points[-1]
    lines.append(f'''<circle cx="{points[0][0]}" cy="{points[0][1]}" r="3.5"/>
<g transform="translate({x} {y})" class="endpoint">
  <circle class="pulse" r="4" fill="none" stroke="black"/>
  <circle r="3.5"/>
</g>''')
    if not interactive:
        return '\n'.join(lines)

    run = longest_run(days)
    if run:
        x1 = points[run.start][0] - step / 2
        lines.append(f'<rect class="streak" x="{x1:.1f}" y="{baseline-113}" width="{len(run)*step:.1f}" height="126"/>')
    peak_index = max(range(len(days)), key=lambda i: days[i][1])
    for i, (day, value) in enumerate(days):
        x, y = points[i]
        if value:
            kind = 'active peak' if value == peak else 'active'
            lines.append(f'<circle class="{kind}" cx="{x}" cy="{y}" r="3.3"/>')
            if i == peak_index:
                label_x = max(46, min(width - 46, x))
                lines.append(f'<text class="small peak-label" x="{label_x}" y="{y-15}" text-anchor="middle">{day:%d %b}</text>')
        label = f'{day:%d %b %Y} · {value:,} contribution' + ('' if value == 1 else 's')
        lines.append(f'''<g class="day" tabindex="0" aria-label="{label}">
  <rect x="{x-step/2:.2f}" y="{baseline-120}" width="{step+0.15:.2f}" height="140" fill="transparent"/>
  <g class="readout" pointer-events="none">
    <path d="M{x} {baseline-113}v126" stroke="black" stroke-dasharray="3 3"/>
    <circle cx="{x}" cy="{y}" r="5" fill="white" stroke="black" stroke-width="2.5"/>
    <text x="{date_x}" y="{date_y}" text-anchor="{anchor}" class="small">{label}</text>
  </g>
</g>''')
    return '\n'.join(lines)


def render(days, mobile, interactive=False):
    width, height = (400, 704) if mobile else (800, 450)
    second = '0 230' if mobile else '400 0'
    bottom = 460 if mobile else 230
    divider = 'M0 230H400' if mobile else 'M400 0V230'
    layout = 'mobile' if mobile else 'desktop'
    if interactive:
        attributes = f'class="{layout} card" width="100%" height="100%"'
        header = ''
    else:
        attributes = f'width="{width}" height="{height}"'
        header = styles(days)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" {attributes} viewBox="0 0 {width} {height}">
{header}
<rect width="{width}" height="{height}" fill="white"/>
<g fill="none" stroke="black" opacity=".26">
  <rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="7"/>
  <path d="{divider}M0 {bottom}H{width}"/>
</g>
<g>{stats(days)}</g>
<g class="languages" transform="translate({second})">{languages()}</g>
<g class="chart" transform="translate(0 {bottom})">{activity(days, width, interactive)}</g>
</svg>
'''


def styles(days, interactive=False):
    css = Path(__file__).with_name('activity.css').read_text(encoding='utf-8')
    if interactive:
        css += Path(__file__).with_name('interaction.css').read_text(encoding='utf-8')
    return f'<title>GitHub activity · {days[0][0]} – {days[-1][0]}</title>\n<style>\n{css}</style>'


def explorer(days):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
{styles(days, interactive=True)}
<rect width="100%" height="100%" fill="white"/>
{render(days, False, interactive=True)}
{render(days, True, interactive=True)}
</svg>
'''


def update_summary(days, version):
    readme = ASSETS.parent / 'README.md'
    text = readme.read_text(encoding='utf-8')
    active = sum(count > 0 for _, count in days)
    total = sum(count for _, count in days)
    summary = (f'12 weeks · {total:,} contributions · {active} active days · '
               f'Go {GO_SHARE}% · TypeScript {100 - GO_SHARE}% by repository')
    updated = re.sub(r'alt="12 weeks · [^"]*"', f'alt="{summary}"', text)
    updated = re.sub(r'(/assets/(?:activity|mobile|explore)\.svg)(?:\?v=[a-f0-9]+)?',
                     rf'\g<1>?v={version}', updated)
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
    svg = explorer(days)
    (ASSETS / 'explore.svg').write_text(svg, encoding='utf-8')
    update_summary(days, sha256(svg.encode()).hexdigest()[:10])


if __name__ == '__main__':
    update()
