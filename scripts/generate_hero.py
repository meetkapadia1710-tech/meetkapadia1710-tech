"""Print the Latverian note: desktop and mobile headers, the tagline, and the link buttons."""
import json
from pathlib import Path

from mask_portrait import portrait
from note_art import braid, palette, rosette, underprint
from outlined_type import Type, svg

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
TAGLINES = (
    'Production-grade AI + full-stack systems',
    'Distributed systems · concurrency · performance',
    'Rule the stack. Ship the product.',
)
MOTTO = 'THE LAST ENGINEER STANDING'
SERIAL = 'MK 1710'


def frame(width, height, ink, inset=14, band=17):
    """Four braided rails with a small rosette pinned over each corner."""
    colors = (ink.emerald, ink.gold, ink.soft)
    middle = inset + band / 2
    rails = (f'<g id="rail">{braid(inset + 12, width - inset - 12, middle, band, 62, colors, 5, .8)}</g>'
             f'<use href="#rail" y="{height - 2 * middle:g}"/>'
             f'<g id="post"><g transform="translate({middle} 0) rotate(90)">'
             f'{braid(inset + 12, height - inset - 12, 0, band, 62, colors, 5, .8)}</g></g>'
             f'<use href="#post" x="{width - 2 * middle:g}"/>')
    inner = inset + band + 6
    lines = (f'<rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="7" stroke-width="2"/>'
             f'<rect x="{inner}" y="{inner}" width="{width - 2 * inner}" height="{height - 2 * inner}" stroke-width="1.200"/>')
    corners = ''
    for index, (x, y) in enumerate(((middle, middle), (width - middle, middle),
                                    (middle, height - middle), (width - middle, height - middle))):
        pin = rosette(f'pin-{index}', [(19, 9, .42, 5, ink.gold)], .8)
        corners += (f'<g transform="translate({x + (6 if index % 2 == 0 else -6)} {y + (6 if index < 2 else -6)})">'
                    f'<circle r="21" fill="{ink.ground}"/>{pin}<circle r="3.200" fill="{ink.gold}"/></g>')
    return f'{rails}<g fill="none" stroke="{ink.line}">{lines}</g>{corners}'


def lettering(text, x, y, label, size, ink, align='left'):
    """Raised banknote capitals: solid ink over a hatched cast shadow."""
    path = text.outline(x, y, label, size, align=align)
    drop = size / 24
    return (f'<path d="{path}" transform="translate({drop:.1f} {drop:.1f})" fill="url(#hatch)" '
            f'stroke="{ink.emerald}" stroke-width="1"/>'
            f'<path d="{path}" fill="{ink.ink}" stroke="{ink.ground}" stroke-width="{size / 30:.1f}" '
            f'paint-order="stroke" stroke-linejoin="round"/>')


def banner(mobile=False, light=False):
    text = Type()
    ink = palette(light)
    width, height = (640, 830) if mobile else (1280, 520)
    title = 'Meet Kapadia'
    subtitle = 'Software Engineer · AI Systems · Full-Stack'
    metadata = "IIIT Vadodara · B.Tech CSE '24–'28 · Gujarat, India"
    bust_x, bust_y, scale = (320, 296, .84) if mobile else (950, 252, .83)
    halo = rosette('halo', [(292, 20, .30, 9, ink.gold), (286, 13, .52, 9, ink.emerald),
                            (180, 9, .60, 8, ink.gold)], .9, .62 if light else .55, ('turn', 'counter'))
    if mobile:
        window = f'<rect x="37" y="-20" width="566" height="{545}"/>'
        words = (f'<rect x="38" y="524" width="564" height="267" fill="{ink.ground}"/>'
                 + braid(38, 602, 524, 15, 47, (ink.gold, ink.emerald), 6, .9)
                 + lettering(text, 320, 634, title, 112, ink, 'center')
                 + text.line(320, 696, subtitle, 28, ink.ink, weight=600, align='center')
                 + text.line(320, 732, metadata, 23, ink.soft, weight=500, align='center')
                 + text.line(320, 772, MOTTO, 21, ink.gold, weight=700, tracking=2.8, align='center'))
    else:
        window = f'<rect x="38" y="-20" width="1204" height="502"/>'
        words = (lettering(text, 78, 220, title, 146, ink)
                 + text.line(84, 290, subtitle, 33, ink.ink, weight=600)
                 + text.line(84, 334, metadata, 26, ink.soft, weight=500)
                 + braid(84, 560, 386, 16, 56, (ink.gold, ink.emerald), 6, .9)
                 + text.line(84, 440, MOTTO, 21, ink.gold, weight=700, tracking=3.2)
                 + text.line(560, 440, SERIAL, 21, ink.ink, 'mono', align='right'))
    art = f'''<defs>
<clipPath id="note"><rect width="{width}" height="{height}" rx="12"/></clipPath>
<clipPath id="window">{window}</clipPath>
<pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="4" height="4" fill="{ink.ground}"/><path d="M0 1h4" stroke="{ink.emerald}" stroke-width="1.700"/></pattern>
</defs>
<style>
  .turn {{animation:turn 240s linear infinite}}
  .counter {{animation:turn 170s linear infinite reverse}}
  .eyes {{animation:wake 9s ease-in-out infinite}}
  @keyframes turn {{to {{transform:rotate(360deg)}}}}
  @keyframes wake {{0%,72%,100% {{opacity:1}} 80% {{opacity:.35}} 84% {{opacity:1}}}}
  @media(prefers-reduced-motion:reduce) {{.turn,.counter,.eyes {{animation:none}}}}
</style>
<g clip-path="url(#note)">
  <rect width="{width}" height="{height}" fill="{ink.ground}"/>
  {underprint(width, height, ink.line, ink.gold, 26 if mobile else 20, .5)}
  {frame(width, height, ink)}
  <g clip-path="url(#window)"><g transform="translate({bust_x} {bust_y}) scale({scale})">{halo}{portrait(light)}</g></g>
  {words}
</g>'''
    return svg(width, height, title,
               f'{MOTTO}. {subtitle}. {metadata}. A banknote engraved with a hooded iron mask.', art, text)


def tagline(light):
    text = Type()
    ink = palette(light)
    lines = ''.join(f'<g class="tag tag-{index}">{text.line(380, 33, label, 31, ink.ink, "serif", align="center")}</g>'
                    for index, label in enumerate(TAGLINES))
    art = f'''<style>
    .tag{{opacity:0}} .tag-0{{opacity:1}}
    @media(prefers-reduced-motion:no-preference){{
      .tag{{animation:rotate 15s infinite;opacity:0}}
      .tag-0{{animation-delay:0s}} .tag-1{{animation-delay:5s}} .tag-2{{animation-delay:10s}}
    }}
    @keyframes rotate{{0%,30%{{opacity:1}}33.3%,100%{{opacity:0}}}}
  </style>{lines}'''
    return svg(760, 46, TAGLINES[0], ' · '.join(TAGLINES), art, text)


GLYPHS = {
    'portfolio': '<circle cx="8" cy="8" r="6.500"/><path d="M1.500 8h13M8 1.500c-4 3-4 10 0 13 4-3 4-10 0-13Z"/>',
    'meetos': '<rect x="1" y="2.500" width="14" height="10" rx="2"/><path d="M4 6l2 2-2 2m4 0h3M5 15h6"/>',
    # Simple Icons 11.15.0, CC0-1.0. LinkedIn was removed from the current catalog.
    'linkedin': '<path fill="currentColor" stroke="none" transform="scale(.66)" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>',
    'email': '<rect x="1" y="3" width="14" height="10" rx="2"/><path d="m2 5 6 5 6-5"/>',
    'codolio': '<path d="M8 1.500 14 5v6l-6 3.500L2 11V5Z M8 5v6M5 6.500v3M11 6.500v3"/>',
}
# Simple Icons 16.40.0, CC0-1.0.
GLYPHS |= {name: f'<path fill="currentColor" stroke="none" transform="scale(.66)" d="{path}"/>'
           for name, path in json.loads((ROOT / 'data/brand_icons.json').read_text(encoding='utf-8')).items()}
BUTTONS = {
    'portfolio': 'Portfolio', 'meetos': 'MeetOS', 'linkedin': 'LinkedIn', 'email': 'Email',
    'github': 'GitHub', 'leetcode': 'LeetCode', 'geeksforgeeks': 'GeeksforGeeks',
    'codechef': 'CodeChef', 'codolio': 'Codolio',
}
NAV = ('Projects', 'Stack', 'Experience', 'Contact')


def button(name, light):
    text = Type()
    ink = palette(light)
    label = BUTTONS[name]
    primary = name == 'portfolio'
    # Equal widths wrap to a tidy two-by-two on phones.
    content = text.measure(label, 16, weight=650) + 24
    width = max(132, round(content + 32))
    start = (width - content) / 2
    fill, color = (ink.emerald, '#04110B') if primary and not light else (
        (ink.emerald, '#F4FAF1') if primary else (ink.ground, ink.ink))
    edge = color if primary else ink.line
    body = (f'<rect x="1" y="1" width="{width - 2}" height="42" rx="5" fill="{fill}" stroke="{ink.emerald if primary else ink.gold}" stroke-width="1.300"/>'
            f'<rect x="4.500" y="4.500" width="{width - 9}" height="35" rx="2.500" fill="none" stroke="{edge}" stroke-opacity="{".5" if primary else "1"}"/>'
            f'<g transform="translate({start - 1:.1f} 14)" color="{color}" stroke="{color}" stroke-width="1.400" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</g>')
    body += text.line(start + 23, 27.5, label, 16, color, weight=650)
    return svg(width, 44, label, f'{label} link', body, text)


def nav(label, light):
    text = Type()
    ink = palette(light)
    width = round(text.measure(label, 17, weight=650) + 18)
    body = (f'<rect width="{width}" height="44" fill="{ink.ground}" fill-opacity="0"/>'
            + text.line(width / 2, 24, label, 17, ink.ink, weight=650, align='center')
            + braid(9, width - 9, 34, 6, 26, (ink.gold, ink.emerald), 3, .9))
    return svg(width, 44, label, f'{label} link', body, text)


def write(name, content):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8', newline='\n')


def main():
    for light in (False, True):
        suffix = '-light' if light else ''
        write(f'header{suffix}.svg', banner(light=light))
        write(f'header-mobile{suffix}.svg', banner(True, light))
        write(f'typing{suffix}.svg', tagline(light))
        for name in BUTTONS:
            write(f'buttons/{name}{suffix}.svg', button(name, light))
        for label in NAV:
            write(f'nav/{label.lower()}{suffix}.svg', nav(label, light))


if __name__ == '__main__':
    main()
