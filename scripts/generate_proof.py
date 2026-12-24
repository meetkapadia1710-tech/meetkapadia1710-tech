"""Render the proof strip, retaining the latest verified values independently."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import urllib.request
import xml.etree.ElementTree as ET

from generate_profile_art import panel
from note_art import palette, rosette, seal
from outlined_type import Type, svg

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'
PUBLISHED_URL = ('https://raw.githubusercontent.com/meetkapadia1710-tech/'
                 'meetkapadia1710-tech/refs/heads/output/proof.svg')
FEEDS = {
    'leetcode': ('https://leetcard.jacoblin.cool/Code-Hacker_17?animation=false',
                 r'<text id="total-solved-text">\s*(\d+)\s*</text>'),
    'codechef': ('https://www.codechef.com/users/neat_otters_97',
                 r'<div class="rating-number">\s*(\d+)'),
}


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=12) as response:
        return response.read().decode('utf-8')


def valid_counts(data):
    return {key: value for key, value in data.items()
            if key in FEEDS and type(value) is int and value > 0}


def latest_counts(checked_in, fetch_text=fetch):
    counts = dict(checked_in)
    try:
        previous = ET.fromstring(fetch_text(PUBLISHED_URL)).findtext(NS + 'metadata')
        counts.update(valid_counts(json.loads(previous or '{}')))
    except (OSError, ValueError, ET.ParseError, AttributeError):
        print('No readable published proof cache; using the checked-in values as fallback.')
    for key, (url, pattern) in FEEDS.items():
        try:
            match = re.search(pattern, fetch_text(url))
            if match is None or int(match[1]) <= 0:
                raise ValueError('rating or solved count not found')
            counts[key] = int(match[1])
        except (OSError, ValueError):
            print(f'{key} unavailable; keeping the last good value.')
    return counts


def render(counts, projects, light, mobile=False):
    text = Type()
    ink = palette(light)
    tiles = ((counts['leetcode'], 'LeetCode solved'), (counts['codechef'], 'CodeChef rating'),
             (projects, 'Flagship projects'))
    width, height = 420 if mobile else 760, 136
    cell = width / len(tiles)
    number, caption, radius = (56, 16, 64) if mobile else (70, 18, 88)
    under, border = panel(width, height, ink)
    parts = []
    for index, (count, label) in enumerate(tiles):
        middle = round((index + .5) * cell, 1)
        mark = rosette(f'tile-{index}', seal(label, radius, (ink.gold, ink.emerald)), .8, .34 if light else .3)
        parts.append(f'<g transform="translate({middle} 60)">{mark}</g>')
        if index:
            parts.append(f'<path d="M{round(index * cell, 1)} 16v104" stroke="{ink.gold}" stroke-width="2.600" '
                         'stroke-linecap="round" stroke-dasharray="0 8"/>')
        parts += [text.line(middle, 82, str(count), number, ink.ink, 'serif', align='center'),
                  text.line(middle, 113, label, caption, ink.ink, weight=600, align='center')]
    description = ' · '.join(f'{count} {label}' for count, label in tiles)
    metadata = f'<metadata>{escape(json.dumps(counts, sort_keys=True))}</metadata>'
    return svg(width, height, 'Profile proof', description,
               f'{metadata}{under}<g clip-path="url(#panel)">{"".join(parts)}</g>{border}', text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'dist')
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    checked_in = valid_counts(json.loads((ROOT / 'data/proof.json').read_text(encoding='utf-8')))
    counts = latest_counts(checked_in) if args.live else checked_in
    projects = json.loads((ROOT / 'data/projects.json').read_text(encoding='utf-8'))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for light, mobile in ((False, False), (True, False), (False, True), (True, True)):
        card = render(counts, len(projects['featured']), light, mobile)
        filename = f'proof{"-mobile" if mobile else ""}{"-light" if light else ""}.svg'
        (args.output_dir / filename).write_text(card, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
