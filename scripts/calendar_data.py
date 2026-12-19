"""Draw 12 weeks of daily activity from the public GitHub calendar."""

from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen

ACCOUNT = 'iamyoungHINA'
DAYS = 12 * 7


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


