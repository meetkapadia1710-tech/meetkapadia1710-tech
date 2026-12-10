"""Render the Avengers: Doomsday countdown using the published US release date."""
import argparse
from datetime import date, datetime, timezone
from pathlib import Path

# https://movies.disney.com/avengers-doomsday
RELEASE_DATE = date(2026, 12, 18)


def render_countdown(today):
    days_left = (RELEASE_DATE - today).days
    release_label = f'{RELEASE_DATE:%b} {RELEASE_DATE.day}, {RELEASE_DATE.year}'.upper()
    if days_left > 0:
        headline = f'{days_left:02d}'
        label = f'{"DAY" if days_left == 1 else "DAYS"} UNTIL {release_label}'
    else:
        headline = 'NOW IN THEATERS'
        label = f'US RELEASE · {release_label}'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="144" viewBox="0 0 400 144" role="img" aria-labelledby="title status">
  <title id="title">Avengers: Doomsday</title>
  <desc id="status">{headline} {label}</desc>
  <rect width="400" height="144" rx="10" fill="#070B09"/>
  <rect x="7" y="7" width="386" height="130" rx="5" fill="#0B120E" stroke="#B08D57"/>
  <path d="M20 38V20h20m320 0h20v18M20 106v18h20m320 0h20v-18" fill="none" stroke="#14532D"/>
  <g text-anchor="middle" font-family="Consolas, Liberation Mono, monospace">
    <text x="200" y="38" fill="#D7E3DC" font-size="21" font-weight="700">AVENGERS: DOOMSDAY</text>
    <text x="200" y="86" fill="#2FBF71" font-size="31" font-weight="700">{headline}</text>
    <text x="200" y="116" fill="#8FA39A" font-size="17">{label}</text>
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
