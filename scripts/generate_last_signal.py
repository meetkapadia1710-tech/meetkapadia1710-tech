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


def latest_public_repo(repositories):
    candidates = [
        (datetime.fromisoformat(repo['pushed_at'].replace('Z', '+00:00')), repo['name'])
        for repo in repositories
        if repo.get('private') is False and repo.get('pushed_at')
    ]
    if not candidates:
        raise ValueError('GitHub returned no public repositories with push dates')
    return max(candidates)


def render_signal(pushed_at, name):
    title = 'Last Signal'
    date = pushed_at.date().isoformat()
    # GitHub slugs allow punctuation but no spaces. Wrap long names at a fixed
    # character limit so the rendered name stays within the strip at any width.
    lines = [name[index:index + 42] for index in range(0, len(name), 42)]
    height = 84 + 24 * len(lines)
    labels = '\n'.join(
        f'    <text x="28" y="{63 + index * 24}" fill="#D7E3DC" font-size="24">{escape(line)}</text>'
        for index, line in enumerate(lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-labelledby="title description">
  <title id="title">{title}</title>
  <desc id="description">Most recently pushed public repository: {escape(name)}, {date} UTC.</desc>
  <rect width="760" height="{height}" rx="10" fill="#070B09"/>
  <rect x="6" y="6" width="748" height="{height - 12}" rx="7" fill="#0B120E" stroke="#B08D57"/>
  <g font-family="Consolas, Liberation Mono, monospace">
    <text x="28" y="31" fill="#2FBF71" font-size="20" font-weight="700">LAST SIGNAL</text>
{labels}
    <text x="28" y="{height - 19}" fill="#8FA39A" font-size="19">{date} UTC</text>
  </g>
  <path d="M682 42h12l6-9 7 16 7-21 8 14h12" fill="none" stroke="#2FBF71" stroke-width="2"/>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('owner')
    parser.add_argument('--output', type=Path, default=Path('dist/last-signal.svg'))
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
            latest = latest_public_repo(json.load(response))
        svg = render_signal(*latest)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(svg, encoding='utf-8')
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f'Last Signal unavailable: {error}\n')


if __name__ == '__main__':
    main()
