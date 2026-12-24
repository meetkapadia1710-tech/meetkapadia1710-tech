"""Render the Doomsday countdown and its permanent internship card."""
import argparse
from datetime import date, datetime, timezone
from html import escape
from pathlib import Path

from note_art import DARK, rosette, seal

# https://movies.disney.com/avengers-doomsday
CARD_DATES = {
    'release': date(2026, 12, 18),
    'internships': date(2027, 1, 1),
}


def countdown_labels(today):
    release = CARD_DATES['release']
    days_left = (release - today).days
    release_label = f'{release:%b} {release.day}, {release.year}'.upper()
    title = 'AVENGERS: DOOMSDAY'
    if days_left > 0:
        headline = f'{days_left:02d}'
        label = f'{"DAY" if days_left == 1 else "DAYS"} UNTIL {release_label}'
    elif today < CARD_DATES['internships']:
        headline = 'NOW IN THEATERS'
        label = f'US RELEASE · {release_label}'
    else:
        title = 'OPEN TO SDE &'
        headline = 'FULL-STACK'
        label = 'INTERNSHIPS'

    return title, headline, label


def render_countdown(today):
    title, headline, label = countdown_labels(today)
    ink = DARK
    mark = rosette('seal', seal('doomsday', 118, (ink.gold, ink.emerald)), .8, .34)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="144" viewBox="0 0 400 144" role="img" aria-labelledby="title status">
  <title id="title">{escape(title)}</title>
  <desc id="status">{headline} {label}</desc>
  <defs><clipPath id="panel"><rect width="400" height="144" rx="8"/></clipPath></defs>
  <rect width="400" height="144" rx="8" fill="{ink.ground}"/>
  <g clip-path="url(#panel)"><g transform="translate(200 76)">{mark}</g></g>
  <g fill="none"><rect x="1" y="1" width="398" height="142" rx="7" stroke="{ink.gold}" stroke-width="1.3"/><rect x="5.5" y="5.5" width="389" height="133" rx="4" stroke="{ink.line}"/></g>
  <g text-anchor="middle" font-family="Georgia, serif">
    <text x="200" y="36" fill="{ink.gold}" font-size="18" font-weight="700">{escape(title)}</text>
    <text x="200" y="88" fill="{ink.ink}" font-size="50" data-face="serif" font-weight="400">{headline}</text>
    <text x="200" y="120" fill="{ink.ink}" font-size="17" font-weight="600">{label}</text>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('dist/doomsday-countdown.svg'))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_countdown(datetime.now(timezone.utc).date()), encoding='utf-8')


if __name__ == '__main__':
    main()
