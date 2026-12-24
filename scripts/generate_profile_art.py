"""Build the section headings, bond-style project cards, ledgers, divider, and footer."""
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from generate_hero import MOTTO, write as write_asset
from note_art import braid, palette, rosette, seal, underprint
from outlined_type import Type, svg

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
CARD_WIDTH = 374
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


def heading(title, light):
    """Lead with the plain section name; the Doomsday name signs the other end of the braid."""
    text = Type()
    ink = palette(light)
    codename, name = title.split(' ', 1)[1].split(' · ', 1)
    start = text.measure(name, 48, 'serif') + 18
    end = 758 - text.measure(codename, 20, weight=700, tracking=1.1) - 18
    art = (text.line(0, 46, name, 48, ink.ink, 'serif')
           + braid(start, end, 32, 18, 54, (ink.emerald, ink.gold), 6, .9)
           + text.line(758, 39, codename, 20, ink.gold, weight=700, tracking=1.1, align='right'))
    return svg(760, 62, title, f'{name}. {codename}.', art, text)


def panel(width, height, ink, name='panel'):
    """Banknote stock with the double keyline every card shares."""
    return (f'<defs><clipPath id="{name}"><rect width="{width}" height="{height}" rx="8"/></clipPath></defs>'
            f'<rect width="{width}" height="{height}" rx="8" fill="{ink.ground}"/>',
            f'<g fill="none"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="7" stroke="{ink.gold}" stroke-width="1.300"/>'
            f'<rect x="5.500" y="5.500" width="{width - 11}" height="{height - 11}" rx="4" stroke="{ink.line}"/></g>')


def stack_lines(text, stack, limit=252):
    """Set the first four technologies as running text, dropping asides that cannot fit."""
    names = [re.sub(r'\s*\([^)]*\)$', '', item) if text.measure(item, 17) > limit else item
             for item in stack[:4]]
    lines = ['']
    for name in names:
        joined = f'{lines[-1]} · {name}' if lines[-1] else name
        if text.measure(joined, 17) <= limit:
            lines[-1] = joined
        else:
            lines.append(name)
    return lines


def project_layout(project):
    text = Type()
    name, _, subtitle = project['name'].partition(' — ')
    subtitles = text.wrap(subtitle, 318, 19, weight=600) if subtitle else []
    titles = text.wrap(name, 230 if project['status'] else 318, 42, 'serif')
    stack = stack_lines(text, project['stack'])
    height = 34 + 42 * len(titles) + 24 * len(subtitles) + 18 + 24 * len(stack) + 54
    return titles, subtitles, stack, height


def project_card(project, height, light):
    text = Type()
    ink = palette(light)
    titles, subtitles, stack, _ = project_layout(project)
    under, border = panel(CARD_WIDTH, height, ink)
    y, parts = 14, []
    for line in titles:
        y += 42
        parts.append(text.line(22, y, line, 42, ink.ink, 'serif'))
    y += 6
    for line in subtitles:
        y += 24
        parts.append(text.line(23, y, line, 19, ink.ink, weight=600))
    y += 14
    for line in stack:
        y += 24
        parts.append(text.line(23, y, line, 17, ink.soft, weight=500))
    link = project['link']
    address = urlsplit(link['url']) if link else None
    if address and address.netloc == 'github.com':
        label = address.path.rstrip('/').split('/')[-1]
    else:
        label = address.netloc if address else 'Private repository'
    parts.append(text.line(23, height - 24, label, 17, ink.emerald if link else ink.soft, weight=700 if link else 500))
    if link:
        x = 23 + text.measure(label, 17, weight=700) + 9
        parts.append(f'<path d="M{x:.1f} {height - 25}l9-9m-7 0h7v7" fill="none" stroke="{ink.emerald}" stroke-width="2"/>')
    if project['status']:
        width = text.measure(project['status'], 14, weight=700, tracking=1.2) + 22
        stamp = (f'<rect x="{-width:.1f}" y="-17" width="{width:.1f}" height="26" rx="3" fill="{ink.ground}" stroke="{ink.gold}" stroke-width="1.600"/>'
                 + text.line(-width + 11, 1, project['status'], 14, ink.gold, weight=700, tracking=1.2))
        parts.append(f'<g transform="translate(350 40) rotate(-4)">{stamp}</g>')
    mark = rosette('seal', seal(project['slug'], 96, (ink.gold, ink.emerald)), .8, .6 if light else .5)
    art = (f'{under}<g clip-path="url(#panel)"><g transform="translate({CARD_WIDTH - 22} {height - 22})">{mark}</g></g>'
           f'{border}{"".join(parts)}')
    description = ' · '.join(filter(None, (project['description'], project['status'],
                                           *project['stack'], link['label'] if link else label)))
    return svg(CARD_WIDTH, height, project['name'], description, art, text)


def plain_markdown(line):
    line = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
    line = re.sub(r'^[^\w*]+\s+', '', line)
    return line.replace('*', '')


def ledger(rows, light, title, headings=None, slug='ledger', mobile=False):
    """A two-column register, or a stacked one that stays legible on phones."""
    text = Type()
    ink = palette(light)
    width, margin = (420, 22) if mobile else (760, 26)
    column = margin if mobile else 276
    parts, y = [], 12
    if headings and not mobile:
        parts += [text.line(margin, 39, headings[0], 19, ink.gold, weight=700),
                  text.line(column, 39, headings[1], 19, ink.gold, weight=700)]
        y = 54
    for index, (name, detail) in enumerate(rows):
        left = text.wrap(name, width - 2 * margin if mobile else 228, 28, 'serif')
        right = text.wrap(detail, width - column - margin, 20 if mobile else 22)
        if index or (headings and not mobile):
            parts.append(f'<path d="M{margin} {y}h{width - 2 * margin}" stroke="{ink.line}"/>')
        parts += [text.line(margin, y + 31 + step * 29, line, 28, ink.ink, 'serif') for step, line in enumerate(left)]
        first = y + 29 * len(left) + 29 if mobile else y + 30
        parts += [text.line(column, first + step * 27, line, 20 if mobile else 22, ink.ink)
                  for step, line in enumerate(right)]
        y += 22 + 29 * len(left) + 27 * len(right) if mobile else 20 + max(29 * len(left), 27 * len(right))
    height = y + 12
    under, border = panel(width, height, ink)
    mark = rosette('seal', seal(slug, 150, (ink.gold, ink.emerald)), .8, .22)
    art = (f'{under}<g clip-path="url(#panel)"><g transform="translate({width - 60} {height - 40})">{mark}</g></g>'
           f'{border}{"".join(parts)}')
    description = '. '.join(f'{name}: {detail}' for name, detail in rows)
    return svg(width, height, title, description, art, text)


ABOUT = (
    ('Name', 'Meet Kapadia'),
    ('Role', 'Software Engineer · AI/ML Engineer · Full-Stack Product Builder'),
    ('Education', 'B.Tech CSE, IIIT Vadodara (2024 – 2028)'),
    ('Location', 'Gujarat, India'),
    ('Open To', 'Software Engineer Internships (SDE) • Full-Stack Engineering Roles • AI/ML & Applied LLM Engineering • Systems & Backend Engineering • Open Source Collaboration'),
)
CERTIFICATIONS = (
    ('Oracle', 'OCI 2025 Generative AI Professional'),
    ('Apna College', 'Delta Full Stack (MERN)'),
    ('IIT Bombay', 'AI Workshop'),
)


def read_fact_tables():
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    for slug, heading_text in (('ai-ml', '| Domain | What I work on |'),
                               ('achievements', '| Recognition | Details |')):
        start = readme.index(heading_text)
        block = readme[start:].split('\n\n', 1)[0].splitlines()
        yield slug, [[plain_markdown(part.strip()) for part in line.strip('|').split('|')]
                     for line in [block[0], *block[2:]]]


def divider(light):
    """A security thread: the rule is a line of microprint."""
    text = Type()
    ink = palette(light)
    phrase = f'{MOTTO} · '
    span = text.measure(phrase, 6.4, weight=700, tracking=.5) + .5
    first = text.line(0, 14.2, phrase, 6.4, ink.soft, weight=700, tracking=.5)
    copies = ''.join(f'<use href="#phrase" x="{index * span:.2f}"/>' for index in range(1, int(760 / span) + 1))
    art = (f'<defs><clipPath id="strip"><path d="M0 0h352v24H0Z M408 0h352v24H408Z"/></clipPath></defs>'
           f'<path d="M0 4.500h352M408 4.500h352M0 19.500h352M408 19.500h352" stroke="{ink.gold}"/>'
           f'<g clip-path="url(#strip)"><g id="phrase">{first}</g>{copies}</g>'
           f'<g transform="translate(380 12)">{rosette("knot", [(11.5, 8, .5, 5, ink.gold)], .7)}'
           f'<circle r="2" fill="{ink.emerald}"/></g>')
    return svg(760, 24, 'Section divider', f'A gold rule set with microprint reading: {MOTTO}.', art, text)


def footer(light):
    """Close on the reverse of the note: the seal rising over the security tint."""
    ink = palette(light)
    halo = rosette('close', [(210, 24, .22, 9, ink.gold), (168, 15, .46, 9, ink.emerald),
                             (92, 9, .62, 8, ink.gold)], .9, .9)
    under, border = panel(760, 150, ink)
    art = (f'{under}<g clip-path="url(#panel)">{underprint(760, 150, ink.emerald, ink.gold, 15, .55)}'
           f'<circle cx="380" cy="168" r="138" fill="{ink.ground}"/>'
           f'<g transform="translate(380 168)">{halo}</g></g>{border}')
    return svg(760, 150, 'Closing seal', 'A gold and emerald rosette rises over engraved waves.', art, Type())


def main():
    groups = json.loads((ROOT / 'data/projects.json').read_text(encoding='utf-8'))
    tables = list(read_fact_tables())
    for light in (False, True):
        suffix = '-light' if light else ''
        for slug, title in HEADINGS.items():
            write_asset(f'headings/{slug}{suffix}.svg', heading(title, light))
        for projects in groups.values():
            height = max(project_layout(project)[-1] for project in projects)
            for project in projects:
                write_asset(f'projects/{project["slug"]}{suffix}.svg', project_card(project, height, light))
        registers = [('boot', 'about', ABOUT, 'About Meet Kapadia', None),
                     ('tables/certifications', 'certifications', CERTIFICATIONS, 'Certifications', ('Issuer', 'Certificate'))]
        registers += [(f'tables/{slug}', slug, table[1:], table[0][0], table[0]) for slug, table in tables]
        for name, slug, rows, title, columns in registers:
            for mobile in (False, True):
                write_asset(f'{name}{"-mobile" if mobile else ""}{suffix}.svg',
                            ledger(rows, light, title, columns, slug, mobile))
        write_asset(f'divider{suffix}.svg', divider(light))
        write_asset(f'footer{suffix}.svg', footer(light))


if __name__ == '__main__':
    main()
