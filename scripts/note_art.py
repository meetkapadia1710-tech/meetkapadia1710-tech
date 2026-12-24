"""Banknote line work shared by every card: palette, lathe rosettes, braids, waves."""
from collections import namedtuple
import hashlib
import math

Palette = namedtuple('Palette', 'ground deep ink soft emerald gold line eye')

# The dark note is printed on deep green stock; the light note is banknote paper.
DARK = Palette('#0A2419', '#061710', '#E3F1E2', '#A9C9B4', '#4CCB87', '#E2B85F', '#2F6B4C', '#6BFFB0')
LIGHT = Palette('#E3EEDF', '#D3E3D0', '#0A3622', '#38604A', '#14704A', '#7C5310', '#9DBFA5', '#0FA765')


def palette(light):
    return LIGHT if light else DARK


def closed(points):
    """Encode a closed outline in tenths of a pixel, for use inside scale(.1)."""
    return encode(points) + 'z'


def encode(points):
    # Round twice: platforms disagree on the last bit of sin and exp, and CI compares bytes.
    steps = [(round(round(x * 10, 6)), round(round(y * 10, 6))) for x, y in points]
    parts = [f'M{steps[0][0]} {steps[0][1]}l']
    for (x0, y0), (x1, y1) in zip(steps, steps[1:]):
        dx, dy = x1 - x0, y1 - y0
        parts.append(f'{"" if parts[-1].endswith("l") or dx < 0 else " "}{dx}{"" if dy < 0 else " "}{dy}')
    return ''.join(parts)


def lathe(radius, petals, depth, twist=0.0):
    """One turn of a geometric lathe: a petalled loop between two radii."""
    count = petals * 12
    points = []
    for index in range(count):
        angle = math.tau * index / count
        swing = .5 + .5 * math.cos(petals * angle)
        reach = radius * (1 - depth * (1 - swing)) * (1 + twist * math.cos(2 * petals * angle))
        points.append((reach * math.cos(angle), reach * math.sin(angle)))
    return closed(points)


def rosette(name, rings, width=.8, opacity=1.0, spin=None):
    """Interlace each ring by rotating one loop; `rings` is (radius, petals, depth, strands, color)."""
    parts = []
    for index, (radius, petals, depth, strands, color) in enumerate(rings):
        loop = f'{name}-{index}'
        turns = ''.join(f'<use href="#{loop}" transform="rotate({360 * step / (petals * strands):.3f})"/>'
                        for step in range(1, strands))
        motion = f' class="{spin[index % len(spin)]}"' if spin else ''
        parts.append(f'<g{motion}><g transform="scale(.1)" fill="none" stroke="{color}" stroke-width="{width * 10:g}">'
                     f'<path id="{loop}" d="{lathe(radius, petals, depth)}"/>{turns}</g></g>')
    return f'<g opacity="{opacity:g}">{"".join(parts)}</g>'


def seal(slug, radius, colors):
    """A rosette nobody else has: its petals, depth and rings come from the slug's hash."""
    seed = hashlib.sha256(slug.encode()).digest()
    outer = 7 + seed[0] % 9
    return [
        (radius, outer, .30 + seed[1] % 5 * .06, 6 + seed[2] % 3, colors[0]),
        (radius * .70, 5 + seed[3] % 8, .42 + seed[4] % 5 * .07, 5 + seed[5] % 3, colors[1]),
        (radius * .36, 4 + seed[6] % 6, .55 + seed[7] % 4 * .08, 5, colors[0]),
    ]


def braid(x0, x1, y, height, period, colors, strands=6, width=.9):
    """Interlaced sine strands, swelling and pinching like an engraved border."""
    parts = []
    for index in range(strands):
        phase = math.tau * index / strands
        count = math.ceil((x1 - x0) / (period / 10))
        points = []
        for step in range(count + 1):
            x = x0 + (x1 - x0) * step / count
            swell = .62 + .38 * math.cos(math.tau * x / (period * 3))
            points.append((x, y + height / 2 * swell * math.sin(math.tau * x / period + phase)))
        parts.append(f'<path d="{encode(points)}" stroke="{colors[index % len(colors)]}"/>')
    return f'<g transform="scale(.1)" fill="none" stroke-width="{width * 10:g}">{"".join(parts)}</g>'


def underprint(width, height, color, gold, lines=22, opacity=.5):
    """The security tint: one family of waves drifting through another."""
    parts = []
    for index in range(lines):
        share = index / (lines - 1)
        y = -20 + share * (height + 40)
        points = []
        count = math.ceil(width / 24)
        for step in range(count + 1):
            x = width * step / count
            points.append((x, y + 13 * math.sin(x / 71 + share * 5.2) + 7 * math.sin(x / 29 - share * 9)))
        parts.append(f'<path d="{encode(points)}" stroke="{gold if index % 5 == 2 else color}"/>')
    return f'<g transform="scale(.1)" fill="none" stroke-width="7" opacity="{opacity:g}">{"".join(parts)}</g>'
