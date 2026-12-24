"""Render the most recently pushed public repository from GitHub's public API."""
import argparse
from datetime import datetime
from html import escape
import json
import os
from pathlib import Path
import re
import urllib.parse
import urllib.request

from note_art import palette, rosette, seal


def latest_public_repo(repositories, profile_repo=''):
    candidates = [
        (datetime.fromisoformat(repo['pushed_at'].replace('Z', '+00:00')), repo['name'])
        for repo in repositories
        if repo.get('private') is False and repo.get('pushed_at') and not repo.get('fork')
        and repo['name'].casefold() != profile_repo.casefold()
    ]
    if not candidates:
        raise ValueError('GitHub returned no public repositories with push dates')
    return max(candidates)


def render_signal(pushed_at, name, light=False):
    title = 'Last Signal'
    date = pushed_at.date().isoformat()
    # GitHub slugs allow punctuation but no spaces. Wrap long names at a fixed
    # character limit so the rendered name stays within the strip at any width.
    lines = [name[index:index + 42] for index in range(0, len(name), 42)]
    height = 82 + 30 * len(lines)
    ink = palette(light)
    labels = '\n'.join(
        f'    <text x="28" y="{68 + index * 30}" fill="{ink.ink}" font-size="34" data-face="serif">{escape(line)}</text>'
        for index, line in enumerate(lines)
    )
    mark = rosette('seal', seal(name, 120, (ink.gold, ink.emerald)), .8, .55)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-labelledby="title description">
  <title id="title">{title}</title>
  <desc id="description">Most recently pushed public repository: {escape(name)}, {date} UTC.</desc>
  <defs><clipPath id="panel"><rect width="760" height="{height}" rx="8"/></clipPath></defs>
  <rect width="760" height="{height}" rx="8" fill="{ink.ground}"/>
  <g clip-path="url(#panel)"><g transform="translate(664 {height / 2:g})">{mark}</g></g>
  <g fill="none"><rect x="1" y="1" width="758" height="{height - 2}" rx="7" stroke="{ink.gold}" stroke-width="1.3"/><rect x="5.5" y="5.5" width="749" height="{height - 11}" rx="4" stroke="{ink.line}"/></g>
  <g font-family="Georgia, serif">
    <text x="28" y="34" fill="{ink.gold}" font-size="18" font-weight="700">Last Signal</text>
{labels}
    <text x="28" y="{height - 18}" fill="{ink.soft}" font-size="18">Pushed {date} UTC</text>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('owner')
    parser.add_argument('--output', type=Path, default=Path('dist/last-signal.svg'))
    parser.add_argument('--light-output', type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9-]+', args.owner):
        parser.error('Expected a GitHub username')
    query = urllib.parse.urlencode({
        'type': 'owner', 'sort': 'pushed', 'direction': 'desc', 'per_page': 100,
    })
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-last-signal'}
    if token := os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = f'Bearer {token}'
    request = urllib.request.Request(f'https://api.github.com/users/{args.owner}/repos?{query}',
                                     headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            latest = latest_public_repo(json.load(response), args.owner)
        svg = render_signal(*latest)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(svg, encoding='utf-8')
        if args.light_output:
            args.light_output.parent.mkdir(parents=True, exist_ok=True)
            args.light_output.write_text(render_signal(*latest, light=True), encoding='utf-8')
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f'Last Signal unavailable: {error}\n')


if __name__ == '__main__':
    main()
