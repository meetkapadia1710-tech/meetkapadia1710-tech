"""Build the committed section headers, project dossiers, and About terminal."""
from html import escape
import json
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
FONT = 'Consolas, Liberation Mono, monospace'
HEADINGS = {
    'about-me': '🛡️ BEHIND THE MASK · About',
    'open-to': '⚔️ OPEN TO COMMAND · Open To',
    'featured-projects': '🏰 CONQUESTS · Featured Projects',
    'more-builds': '🗡️ SIDE CAMPAIGNS · More Builds',
    'tech-stack': '🔩 THE ARSENAL · Tech Stack',
    'ai--ml-engineering': '🧪 LATVERIAN SORCERY × SCIENCE · AI / ML',
    'experience': '👑 THE DOMAIN · Experience',
    'achievements': '🎖️ SPOILS OF WAR · Achievements',
    'certifications': '📜 DECREES · Certifications',
    'coding-profiles': '⚙️ COMBAT LOGS · Coding Profiles',
    'github-analytics': '📡 SURVEILLANCE · GitHub Analytics',
    'contribution-activity': '🌧️ SIGNAL IN THE RAIN · Contribution Activity',
    'current-focus': '🔥 CURRENT CAMPAIGN · Current Focus',
    'connect': '✉️ REQUEST AN AUDIENCE · Connect',
}


def svg(width, height, title, description, contents):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
  <title id="title">{escape(title)}</title>
  <desc id="description">{escape(description)}</desc>
  {contents}
</svg>
'''


def write_asset(name, content):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='\n') as file:
        file.write(content)


def text(x, y, content, size, color, *, bold=False):
    weight = ' font-weight="700"' if bold else ''
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}"{weight}>{escape(content)}</text>'


def heading(title, light):
    background, foreground, bronze = (
        ('#EEF2EE', '#14532D', '#8A6A35') if light else ('#0B120E', '#D7E3DC', '#B08D57')
    )
    main, subtitle = title.split(' · ', 1)
    art = f'''<defs>
    <radialGradient id="glow"><stop stop-color="#2FBF71" stop-opacity=".16"/><stop offset="1" stop-color="#2FBF71" stop-opacity="0"/></radialGradient>
  </defs>
  <rect width="760" height="88" rx="8" fill="{background}"/>
  <ellipse cx="225" cy="44" rx="225" ry="42" fill="url(#glow)"/>
  <path d="M12 33V12h34m668 0h34v21M12 55v21h34m668 0h34V55M675 45h44m-8-5 8 5-8 5" fill="none" stroke="{bronze}" stroke-width="1.6"/>
  <g font-family="{FONT}">
    {text(30, 40, main, 30, foreground, bold=True)}
    {text(30, 68, subtitle, 23, '#14532D' if light else '#8FA39A')}
  </g>'''
    return svg(760, 88, title, subtitle, art)


def project_content(project):
    parts = []
    y = 48
    name, _, subtitle = project['name'].partition(' — ')
    for label, size, limit, color in ((name, 28, 19, '#D7E3DC'),
                                      (subtitle, 19, 28, '#2FBF71')):
        for line in wrap(label, width=limit, break_on_hyphens=False):
            parts.append(text(22, y, line, size, color, bold=True))
            y += size + 3
    for line in wrap(project['description'], width=31, break_on_hyphens=False):
        parts.append(text(22, y, line, 17, '#D7E3DC'))
        y += 21
    if project['status']:
        label = project['status']
        parts.append(f'<rect x="22" y="{y - 10}" width="{len(label) * 10 + 18}" height="22" rx="4" fill="#14532D"/>')
        parts.append(text(31, y + 6, label, 15, '#D7E3DC', bold=True))
        y += 29
    x = 22
    y += 8
    for chip in project['stack']:
        for label in wrap(chip, width=32, break_on_hyphens=False):
            width = len(label) * 9 + 14
            if x + width > 338:
                x = 22
                y += 27
            parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="21" rx="4" fill="#0B120E" stroke="#8FA39A"/>')
            parts.append(text(x + 7, y + 15, label, 14, '#D7E3DC'))
            x += width + 6
    y += 44
    link = project['link']
    label = link['label'] if link else project['source_note']
    for line in wrap(label, width=35, break_on_hyphens=False):
        parts.append(text(22, y, line, 14, '#B08D57'))
        y += 18
    return y + 9, '\n    '.join(parts)


def project_card(project, height, labels):
    art = f'''<rect width="360" height="{height}" rx="11" fill="#070B09"/>
  <rect x="7" y="7" width="346" height="{height - 14}" rx="7" fill="#0B120E" stroke="#8FA39A" stroke-width="2"/>
  <path d="M17 31V17h54m218 0h54v14M17 {height-31}v14h54m218 0h54v-14" fill="none" stroke="#B08D57" stroke-width="1.4"/>
  <g font-family="{FONT}">
    {labels}
  </g>'''
    description = ' · '.join(filter(None, (project['description'], project['status'],
                                           *project['stack'], project['link']['label']
                                           if project['link'] else project['source_note'])))
    return svg(360, height, project['name'], description, art)


def boot_card():
    lines = (
        ('Name', 'Meet Kapadia'),
        ('Role', 'Software Engineer · AI/ML Engineer · Full-Stack Product Builder'),
        ('Education', 'B.Tech CSE, IIIT Vadodara (2024 – 2028)'),
        ('Location', 'Gujarat, India'),
        ('Open To', 'Software Engineer Internships (SDE) • Full-Stack Engineering Roles • AI/ML & Applied LLM Engineering • Systems & Backend Engineering • Open Source Collaboration'),
    )
    y = 39
    rows = []
    for index, (label, value) in enumerate(lines):
        fragments = wrap(f'{label} › {value}', width=59, break_on_hyphens=False)
        spans = ''.join(f'<tspan x="26" dy="{24 if i else 0}">{escape(line)}</tspan>'
                        for i, line in enumerate(fragments))
        rows.append(f'<text class="boot-line" style="animation-delay:{index * .33:.2f}s" x="26" y="{y}">{spans}</text>')
        y += len(fragments) * 24 + 11
    art = f'''<style>
    @media (prefers-reduced-motion: no-preference) {{
      .boot-line {{ animation: type .65s steps(44, end) both; }}
    }}
    @keyframes type {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0); }} }}
  </style>
  <rect width="760" height="{y}" rx="9" fill="#070B09"/>
  <rect x="6" y="6" width="748" height="{y - 12}" rx="6" fill="#0B120E" stroke="#B08D57"/>
  <g font-family="{FONT}" font-size="19" fill="#5CFFA0">
    {' '.join(rows)}
  </g>'''
    return svg(760, y, 'About Meet Kapadia',
               '. '.join(f'{label}: {value}' for label, value in lines), art)


def light_chrome():
    header = (ASSETS / 'header.svg').read_text(encoding='utf-8')
    field, rest = header.split('</linearGradient>', 1)
    field = field.replace('#070B09', '#EEF2EE').replace('#0B120E', '#EEF2EE').replace('#0E3B20', '#C5D1CB')
    rest = rest.replace('#B08D57', '#8A6A35')
    rest = rest.replace('fill="#D7E3DC" font-family=', 'fill="#14532D" font-family=')
    rest = rest.replace('fill="#070B09" opacity=".56"', 'fill="#C5D1CB" opacity=".66"')
    write_asset('header-light.svg', field + '</linearGradient>' + rest)

    footer = (ASSETS / 'footer.svg').read_text(encoding='utf-8')
    write_asset('footer-light.svg', footer.replace('#070B09', '#EEF2EE').replace('#B08D57', '#8A6A35'))

    divider = (ASSETS / 'divider.svg').read_text(encoding='utf-8')
    divider = divider.replace('#B08D57', '#8A6A35').replace('#0E3B20', '#14532D')
    divider = divider.replace('  <path', '  <rect width="820" height="18" rx="4" fill="#EEF2EE"/>\n  <path', 1)
    write_asset('divider-light.svg', divider)


def main():
    light_chrome()
    for slug, title in HEADINGS.items():
        write_asset(f'headings/{slug}.svg', heading(title, False))
        write_asset(f'headings/{slug}-light.svg', heading(title, True))
    groups = json.loads((ROOT / 'data/projects.json').read_text(encoding='utf-8'))
    for projects in groups.values():
        layouts = [project_content(project) for project in projects]
        height = max(used for used, _ in layouts)
        for project, (_, labels) in zip(projects, layouts):
            write_asset(f'projects/{project["slug"]}.svg', project_card(project, height, labels))
    write_asset('boot.svg', boot_card())


if __name__ == '__main__':
    main()
